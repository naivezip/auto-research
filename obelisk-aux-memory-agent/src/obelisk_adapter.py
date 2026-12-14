"""Production Obelisk SQLite adapter (`naivezip/obelisk` schema.sql -> LazyScoutHarness).

Reads directly from `~/.obelisk/obelisk.sqlite` (`sessions`, `messages`, `tool_calls`,
`tool_results`, `memories`) in read-only mode with zero schema modifications.
Resolves per-event Git commit ancestry deterministically from `(git_branch, timestamp)`.
"""

from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
import re
from typing import Dict, List, Optional, Tuple

from lazy_scout import GitOracle, ObeliskEvent, ObeliskStore

EXIT_CODE_RE = re.compile(r"Exit code\s+(\d+)", re.I)


def _parse_iso_timestamp(ts: Optional[str]) -> float:
    if not ts:
        return 0.0
    try:
        cleaned = ts.replace("Z", "+00:00")
        return datetime.fromisoformat(cleaned).timestamp()
    except ValueError:
        try:
            return float(ts)
        except ValueError:
            return 0.0


def _normalize_rel_path(raw_path: Optional[str], repo_root: Path) -> Optional[str]:
    if not raw_path:
        return None
    p = Path(raw_path)
    if p.is_absolute():
        try:
            return p.resolve().relative_to(repo_root.resolve()).as_posix()
        except ValueError:
            return None
    return p.as_posix().lstrip("./")


def _extract_command_and_paths(input_json: Optional[str], file_path: Optional[str], repo_root: Path) -> Tuple[str, Tuple[str, ...]]:
    cmd = ""
    paths: List[str] = []
    norm_fp = _normalize_rel_path(file_path, repo_root)
    if norm_fp:
        paths.append(norm_fp)
    if input_json:
        try:
            payload = json.loads(input_json)
            if isinstance(payload, dict):
                cmd = str(payload.get("command") or payload.get("cmd") or "")
                for key in ("file_path", "path", "target_file"):
                    cand = _normalize_rel_path(payload.get(key), repo_root)
                    if cand and cand not in paths:
                        paths.append(cand)
        except json.JSONDecodeError:
            pass
    return cmd, tuple(paths)


class RealObeliskStore(ObeliskStore):
    """Read-only adapter over `naivezip/obelisk` production `schema.sql`."""

    def __init__(self, db_path: Path, project_filter: str, git: GitOracle):
        super().__init__(db_path=db_path, repo_id=project_filter, git=git)
        self._branch_commit_cache: Dict[Tuple[str, str], str] = {}

    def _resolve_commit_for_event(self, branch: Optional[str], iso_ts: Optional[str]) -> str:
        """Resolve the nearest Git commit on `branch` at or before `iso_ts`."""
        ref = (branch or "").strip() or self.git.current_branch()
        ts_key = (iso_ts or "").strip()
        cache_key = (ref, ts_key)
        if cache_key in self._branch_commit_cache:
            return self._branch_commit_cache[cache_key]

        args = ["rev-list", "-n", "1"]
        if ts_key:
            args.extend(["--before", ts_key])
        args.append(ref)
        res = self.git._run_git(args)
        sha = res.stdout.strip() if res.returncode == 0 else ""
        if not sha:
            tip = self.git._run_git(["rev-parse", "--verify", ref])
            sha = tip.stdout.strip() if tip.returncode == 0 else ""
        self._branch_commit_cache[cache_key] = sha
        return sha

    def _detect_polarity_and_exit(self, is_error: int, content: str) -> Tuple[str, int]:
        m = EXIT_CODE_RE.search(content or "")
        exit_code = int(m.group(1)) if m else (1 if is_error else 0)
        polarity = "negative" if (is_error or exit_code != 0) else "positive"
        return polarity, exit_code

    def _load_all_matching_events(self) -> List[ObeliskEvent]:
        events: List[ObeliskEvent] = []
        repo_root = self.git.repo_root

        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT
                    tc.id AS event_id,
                    s.project AS project,
                    s.project_path AS project_path,
                    s.git_branch AS git_branch,
                    m.timestamp AS timestamp,
                    tc.name AS tool_name,
                    tc.input_json AS input_json,
                    COALESCE(tr.file_path, tc.file_path) AS file_path,
                    tr.content AS content,
                    COALESCE(tr.is_error, 0) AS is_error
                FROM tool_calls tc
                JOIN tool_results tr ON tr.tool_use_id = tc.id
                LEFT JOIN messages m ON m.uuid = tc.message_uuid
                JOIN sessions s ON s.id = tc.session_id
                WHERE (s.project = ? OR s.project_path = ? OR ? = '*')
                ORDER BY COALESCE(m.timestamp, s.started_at) DESC
                LIMIT 500
                """,
                (self.repo_id, str(repo_root), self.repo_id),
            ).fetchall()

            for r in rows:
                commit_sha = self._resolve_commit_for_event(r["git_branch"], r["timestamp"])
                if not self.git.is_causal_ancestor(commit_sha):
                    continue
                content = r["content"] or ""
                polarity, exit_code = self._detect_polarity_and_exit(int(r["is_error"]), content)
                cmd, paths = _extract_command_and_paths(r["input_json"], r["file_path"], repo_root)
                if not paths:
                    continue
                first_line = (content.strip().splitlines()[0] if content.strip() else cmd or r["tool_name"])[:120]
                events.append(
                    ObeliskEvent(
                        event_id=f"tr:{r['event_id']}",
                        repo_id=r["project"] or self.repo_id,
                        branch=r["git_branch"] or "",
                        commit_sha=commit_sha,
                        timestamp=_parse_iso_timestamp(r["timestamp"]),
                        event_type=f"tool:{r['tool_name']}",
                        polarity=polarity,
                        command=cmd or r["tool_name"] or "",
                        exit_code=exit_code,
                        anchor_paths=paths,
                        anchor_symbols=(),
                        summary=first_line,
                        content=content,
                    )
                )

            mem_rows = conn.execute(
                """
                SELECT
                    mem.id AS id,
                    mem.project AS project,
                    s.git_branch AS git_branch,
                    mem.path AS path,
                    mem.anchors AS anchors,
                    mem.summary AS summary,
                    mem.created_at AS created_at
                FROM memories mem
                LEFT JOIN sessions s ON s.id = mem.session_id
                WHERE mem.deleted_at IS NULL
                  AND (mem.project = ? OR s.project_path = ? OR ? = '*')
                ORDER BY mem.created_at DESC
                LIMIT 200
                """,
                (self.repo_id, str(repo_root), self.repo_id),
            ).fetchall()

            for mr in mem_rows:
                commit_sha = self._resolve_commit_for_event(mr["git_branch"], mr["created_at"])
                if not self.git.is_causal_ancestor(commit_sha):
                    continue
                rel = _normalize_rel_path(mr["path"], repo_root)
                if not rel:
                    continue
                summary = mr["summary"] or ""
                is_neg = bool(re.search(r"\b(fail|error|trap|bug|never|avoid|broken|pitfall)\b", summary, re.I))
                events.append(
                    ObeliskEvent(
                        event_id=f"mem:{mr['id']}",
                        repo_id=mr["project"] or self.repo_id,
                        branch=mr["git_branch"] or "",
                        commit_sha=commit_sha,
                        timestamp=_parse_iso_timestamp(mr["created_at"]),
                        event_type="memory",
                        polarity="negative" if is_neg else "positive",
                        command="",
                        exit_code=1 if is_neg else 0,
                        anchor_paths=(rel,),
                        anchor_symbols=(),
                        summary=summary[:120],
                        content=summary,
                    )
                )

        events.sort(key=lambda e: e.timestamp, reverse=True)
        return events

    def fetch_causal_events(
        self,
        *,
        polarity_filter: Optional[str] = None,
        path_prefix: Optional[str] = None,
        query: Optional[str] = None,
        limit: int = 50,
    ) -> List[ObeliskEvent]:
        all_events = self._load_all_matching_events()
        tokens = [t.lower() for t in re.split(r"\W+", query or "") if len(t) >= 2]
        out: List[ObeliskEvent] = []
        for evt in all_events:
            if polarity_filter in ("negative", "positive") and evt.polarity != polarity_filter:
                continue
            if path_prefix and not any(p.startswith(path_prefix) for p in evt.anchor_paths):
                continue
            if tokens:
                haystack = f"{evt.summary} {evt.content} {' '.join(evt.anchor_paths)} {evt.command}".lower()
                if not any(tok in haystack for tok in tokens):
                    continue
            out.append(evt)
            if len(out) >= limit:
                break
        return out

    def get_causal_event(self, event_id: str) -> Optional[ObeliskEvent]:
        for evt in self._load_all_matching_events():
            if evt.event_id == event_id:
                return evt
        return None
