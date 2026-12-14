"""Lazy-Scout: Signposted Mid-Session Pull via a Harness-Bounded Auxiliary Memory Agent.

Zero-dependency Python 3 implementation of the M0 spine for `aris/obelisk-aux-memory-agent`:
  - Stage 0: Zero-LLM deterministic polarity-matched signpost index (<= 100 tokens)
  - Stage 1: Neutral `ask_project_memory` pull interface + proactive/reactive telemetry
  - Stage 2: Harness-bounded 3-step read-only Auxiliary Memory Agent FSM
  - Stage 3: Mechanical Repo-Oracle verification gate + Diff-Conditioned Ghost Tagging
"""

from __future__ import annotations

import ast
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re
import sqlite3
import subprocess
from typing import Any, Callable, Dict, List, Literal, Optional, Sequence, Set, Tuple

PolarityArm = Literal["negative_only", "positive_only", "anchored_mixed"]
InvocationMode = Literal["proactive", "reactive"]

SIGNPOST_TOKEN_CAP = 100
RESPONSE_TOKEN_CAP = 400
MAX_SIGNPOST_CLUSTERS = 5
MAX_AUX_STEPS = 3
MAX_READ_CALLS_PER_STEP = 3

READ_ONLY_TOOLS = frozenset({"obelisk_search", "obelisk_read_span", "repo_peek_symbols"})
TERMINAL_TOOLS = frozenset({"emit_cards", "abstain"})

ANTI_OVERVIEW_PATTERNS = (
    re.compile(r"\bthis (repo|repository|project|codebase) (is|implements|provides)\b", re.I),
    re.compile(r"\bhigh[- ]level overview\b", re.I),
    re.compile(r"\bdirectory structure\b", re.I),
)


def estimate_tokens(text: str) -> int:
    """Conservative char/4 token estimate for deterministic offline budgets."""
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)


@dataclass(frozen=True)
class ObeliskEvent:
    event_id: str
    repo_id: str
    branch: str
    commit_sha: str
    timestamp: float
    event_type: str
    polarity: str  # "negative" | "positive"
    command: str
    exit_code: int
    anchor_paths: Tuple[str, ...]
    anchor_symbols: Tuple[str, ...]
    summary: str
    content: str


@dataclass(frozen=True)
class MemoryCard:
    polarity: str  # "negative" | "positive"
    anchor_path: str
    anchor_symbol: Optional[str]
    executable_check: str
    note: str
    evidence_event_id: str
    status_tag: str = ""


@dataclass
class GateDecision:
    accepted: List[MemoryCard] = field(default_factory=list)
    dropped: List[Dict[str, str]] = field(default_factory=list)
    rendered_text: str = ""
    rendered_tokens: int = 0


@dataclass
class TelemetryRecord:
    mode: InvocationMode
    arm_polarity: PolarityArm
    question: str
    touched_paths: List[str]
    recent_error: Optional[str]
    aux_steps_used: int
    observed_event_ids: List[str]
    accepted_count: int
    dropped_reasons: List[str]
    abstained: bool
    abstain_reason: Optional[str]
    response_tokens: int


class GitOracle:
    """Deterministic Git DAG & diff-hunk inspector for the live repository."""

    def __init__(self, repo_root: Path):
        self.repo_root = Path(repo_root).resolve()
        self._ancestor_cache: Dict[str, bool] = {}

    def _run_git(self, args: Sequence[str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *args],
            cwd=str(self.repo_root),
            capture_output=True,
            text=True,
            check=False,
        )

    def head_sha(self) -> str:
        res = self._run_git(["rev-parse", "HEAD"])
        if res.returncode != 0:
            raise RuntimeError(f"Failed to read git HEAD: {res.stderr.strip()}")
        return res.stdout.strip()

    def current_branch(self) -> str:
        res = self._run_git(["rev-parse", "--abbrev-ref", "HEAD"])
        return res.stdout.strip() if res.returncode == 0 else "UNKNOWN"

    def is_causal_ancestor(self, commit_sha: str) -> bool:
        if not commit_sha:
            return False
        if commit_sha in self._ancestor_cache:
            return self._ancestor_cache[commit_sha]
        res = self._run_git(["merge-base", "--is-ancestor", commit_sha, "HEAD"])
        is_anc = res.returncode == 0
        self._ancestor_cache[commit_sha] = is_anc
        return is_anc

    def path_exists(self, rel_path: str) -> bool:
        if not rel_path or rel_path.startswith("/") or ".." in Path(rel_path).parts:
            return False
        return (self.repo_root / rel_path).exists()

    def diff_modified_line_ranges(self, from_commit: str, rel_path: str) -> List[Tuple[int, int]]:
        """Return 1-indexed (start, end) line ranges modified in HEAD relative to from_commit."""
        res = self._run_git(["diff", "-U0", "-M", f"{from_commit}..HEAD", "--", rel_path])
        if res.returncode != 0 or not res.stdout.strip():
            return []
        ranges: List[Tuple[int, int]] = []
        for line in res.stdout.splitlines():
            if not line.startswith("@@ "):
                continue
            m = re.search(r"\+(\d+)(?:,(\d+))?", line)
            if not m:
                continue
            start = int(m.group(1))
            count = int(m.group(2)) if m.group(2) is not None else 1
            if count == 0:
                ranges.append((max(1, start), max(1, start + 1)))
            else:
                ranges.append((start, start + count - 1))
        return ranges

    def ast_symbol_span(self, rel_path: str, symbol: str) -> Optional[Tuple[int, int]]:
        """Return 1-indexed (lineno, end_lineno) for a Python symbol definition, or None."""
        full_path = self.repo_root / rel_path
        if not full_path.exists() or full_path.suffix != ".py":
            return None
        try:
            tree = ast.parse(full_path.read_text(encoding="utf-8"))
        except SyntaxError:
            return None
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if node.name == symbol:
                    return (node.lineno, getattr(node, "end_lineno", node.lineno))
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == symbol:
                        return (node.lineno, getattr(node, "end_lineno", node.lineno))
        return None

    def list_python_symbols(self, rel_path: str) -> List[Dict[str, Any]]:
        """List top-level and class-level Python definitions for repo_peek_symbols."""
        full_path = self.repo_root / rel_path
        if not full_path.exists() or full_path.suffix != ".py":
            return []
        try:
            tree = ast.parse(full_path.read_text(encoding="utf-8"))
        except SyntaxError:
            return []
        symbols: List[Dict[str, Any]] = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                symbols.append(
                    {
                        "name": node.name,
                        "kind": type(node).__name__,
                        "lineno": node.lineno,
                        "end_lineno": getattr(node, "end_lineno", node.lineno),
                    }
                )
        symbols.sort(key=lambda s: s["lineno"])
        return symbols


class ObeliskStore:
    """Read-only SQLite client over Obelisk trajectories with Git-DAG causal filtering."""

    def __init__(self, db_path: Path, repo_id: str, git: GitOracle):
        self.db_path = Path(db_path)
        self.repo_id = repo_id
        self.git = git

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        return conn

    def _row_to_event(self, row: sqlite3.Row) -> ObeliskEvent:
        paths = tuple(json.loads(row["anchor_paths"] or "[]"))
        symbols = tuple(json.loads(row["anchor_symbols"] or "[]"))
        return ObeliskEvent(
            event_id=row["event_id"],
            repo_id=row["repo_id"],
            branch=row["branch"],
            commit_sha=row["commit_sha"],
            timestamp=float(row["timestamp"]),
            event_type=row["event_type"],
            polarity=row["polarity"],
            command=row["command"] or "",
            exit_code=int(row["exit_code"]),
            anchor_paths=paths,
            anchor_symbols=symbols,
            summary=row["summary"] or "",
            content=row["content"] or "",
        )

    def fetch_causal_events(
        self,
        *,
        polarity_filter: Optional[str] = None,
        path_prefix: Optional[str] = None,
        query: Optional[str] = None,
        limit: int = 50,
    ) -> List[ObeliskEvent]:
        """Return events strictly from causal ancestors of HEAD."""
        sql = "SELECT * FROM events WHERE repo_id = ?"
        params: List[Any] = [self.repo_id]
        if polarity_filter in ("negative", "positive"):
            sql += " AND polarity = ?"
            params.append(polarity_filter)
        if query:
            tokens = [t.strip() for t in re.split(r"\W+", query) if len(t.strip()) >= 2]
            if tokens:
                clauses = []
                for tok in tokens[:6]:
                    clauses.append("(summary LIKE ? OR content LIKE ? OR anchor_paths LIKE ? OR command LIKE ?)")
                    like = f"%{tok}%"
                    params.extend([like, like, like, like])
                sql += " AND (" + " OR ".join(clauses) + ")"
        sql += " ORDER BY timestamp DESC"

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()

        results: List[ObeliskEvent] = []
        for row in rows:
            evt = self._row_to_event(row)
            if not self.git.is_causal_ancestor(evt.commit_sha):
                continue
            if path_prefix and not any(p.startswith(path_prefix) for p in evt.anchor_paths):
                continue
            results.append(evt)
            if len(results) >= limit:
                break
        return results

    def get_causal_event(self, event_id: str) -> Optional[ObeliskEvent]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM events WHERE repo_id = ? AND event_id = ?",
                (self.repo_id, event_id),
            ).fetchone()
        if not row:
            return None
        evt = self._row_to_event(row)
        if not self.git.is_causal_ancestor(evt.commit_sha):
            return None
        return evt

    def has_later_causal_pass(self, anchor_path: str, after_timestamp: float) -> bool:
        """Check if a later causal passing run touched `anchor_path`."""
        events = self.fetch_causal_events(polarity_filter="positive", limit=100)
        for evt in events:
            if evt.timestamp > after_timestamp and evt.exit_code == 0 and anchor_path in evt.anchor_paths:
                return True
        return False


def build_signpost_index(
    store: ObeliskStore,
    git: GitOracle,
    arm_polarity: PolarityArm,
    max_clusters: int = MAX_SIGNPOST_CLUSTERS,
    max_tokens: int = SIGNPOST_TOKEN_CAP,
) -> str:
    """Stage 0: Zero-LLM deterministic polarity-matched Turn-0 Awareness Index (<=100 tokens)."""
    pol_filter = None
    if arm_polarity == "negative_only":
        pol_filter = "negative"
    elif arm_polarity == "positive_only":
        pol_filter = "positive"

    events = store.fetch_causal_events(polarity_filter=pol_filter, limit=100)
    clusters: Dict[Tuple[str, str], List[ObeliskEvent]] = {}
    for evt in events:
        live_paths = [p for p in evt.anchor_paths if git.path_exists(p)]
        if not live_paths:
            continue
        primary = live_paths[0]
        key = (evt.polarity, primary)
        clusters.setdefault(key, []).append(evt)

    if not clusters:
        return ""

    ranked = sorted(
        clusters.items(),
        key=lambda item: max(e.timestamp for e in item[1]),
        reverse=True,
    )[:max_clusters]

    lines: List[str] = []
    for (pol, path), evts in ranked:
        tag = "[HAZARD]" if pol == "negative" else "[PATTERN]"
        hint = evts[0].summary.strip().replace("\n", " ")[:48]
        count = len(evts)
        noun = "failures" if pol == "negative" else "patterns"
        line = f"{tag} {path} ({count} {noun}: {hint})"
        candidate = "\n".join(lines + [line])
        if estimate_tokens(candidate) > max_tokens:
            break
        lines.append(line)

    return "\n".join(lines)


def verify_cards(
    candidate_cards: Sequence[MemoryCard],
    observed_ids: Set[str],
    store: ObeliskStore,
    git: GitOracle,
    arm_polarity: PolarityArm,
    max_tokens: int = RESPONSE_TOKEN_CAP,
) -> GateDecision:
    """Stage 3: Mechanical Repo-Oracle verification + Diff-Conditioned Ghost Tagging."""
    decision = GateDecision()

    for card in candidate_cards:
        if card.evidence_event_id not in observed_ids:
            decision.dropped.append(
                {"evidence_event_id": card.evidence_event_id, "reason": "unobserved_provenance"}
            )
            continue

        evt = store.get_causal_event(card.evidence_event_id)
        if evt is None:
            decision.dropped.append(
                {"evidence_event_id": card.evidence_event_id, "reason": "non_causal_or_missing_event"}
            )
            continue

        if arm_polarity == "negative_only" and card.polarity != "negative":
            decision.dropped.append(
                {"evidence_event_id": card.evidence_event_id, "reason": "polarity_arm_mismatch"}
            )
            continue
        if arm_polarity == "positive_only" and card.polarity != "positive":
            decision.dropped.append(
                {"evidence_event_id": card.evidence_event_id, "reason": "polarity_arm_mismatch"}
            )
            continue

        if any(pat.search(card.note) for pat in ANTI_OVERVIEW_PATTERNS):
            decision.dropped.append(
                {"evidence_event_id": card.evidence_event_id, "reason": "generic_overview_rejected"}
            )
            continue

        if not git.path_exists(card.anchor_path):
            decision.dropped.append(
                {"evidence_event_id": card.evidence_event_id, "reason": "missing_anchor_path"}
            )
            continue

        sym_span: Optional[Tuple[int, int]] = None
        if card.anchor_symbol:
            if card.anchor_path.endswith(".py"):
                sym_span = git.ast_symbol_span(card.anchor_path, card.anchor_symbol)
                if sym_span is None:
                    decision.dropped.append(
                        {"evidence_event_id": card.evidence_event_id, "reason": "missing_ast_symbol"}
                    )
                    continue

        diff_ranges = git.diff_modified_line_ranges(evt.commit_sha, card.anchor_path)
        if sym_span is not None:
            s_start, s_end = sym_span
            hunk_modified = any(not (d_end < s_start or d_start > s_end) for d_start, d_end in diff_ranges)
        else:
            hunk_modified = bool(diff_ranges)

        later_pass = store.has_later_causal_pass(card.anchor_path, evt.timestamp)

        if card.polarity == "negative":
            if hunk_modified and later_pass:
                decision.dropped.append(
                    {"evidence_event_id": card.evidence_event_id, "reason": "FIXED_IN_CODE"}
                )
                continue
            elif (not hunk_modified) and later_pass:
                status_tag = "[TRAP — prior workaround passed]"
            elif (not hunk_modified) and (not later_pass):
                status_tag = "[ACTIVE_HAZARD]"
            else:
                status_tag = "[DRIFTED_HAZARD]"
        else:
            if hunk_modified:
                decision.dropped.append(
                    {"evidence_event_id": card.evidence_event_id, "reason": "DRIFTED_PATTERN"}
                )
                continue
            status_tag = "[VERIFIED_PATTERN]"

        verified = MemoryCard(
            polarity=card.polarity,
            anchor_path=card.anchor_path,
            anchor_symbol=card.anchor_symbol,
            executable_check=card.executable_check,
            note=card.note,
            evidence_event_id=card.evidence_event_id,
            status_tag=status_tag,
        )

        rendered_line = _render_card(verified)
        next_text = (decision.rendered_text + "\n" + rendered_line).strip()
        if estimate_tokens(next_text) > max_tokens:
            decision.dropped.append(
                {"evidence_event_id": card.evidence_event_id, "reason": "token_budget_exceeded"}
            )
            continue

        decision.accepted.append(verified)
        decision.rendered_text = next_text
        decision.rendered_tokens = estimate_tokens(next_text)

    return decision


def _render_card(card: MemoryCard) -> str:
    sym = f"::{card.anchor_symbol}" if card.anchor_symbol else ""
    check = f" | check: `{card.executable_check}`" if card.executable_check else ""
    return f"{card.status_tag} {card.anchor_path}{sym} — {card.note}{check} (src: {card.evidence_event_id})"


AuxStepFn = Callable[[int, Sequence[str], List[Dict[str, Any]]], List[Dict[str, Any]]]


class LazyScoutHarness:
    """Unified Stage 0 + Stage 1 + Stage 2 (3-Step FSM) + Stage 3 Repo-Oracle Harness."""

    def __init__(
        self,
        repo_root: Path,
        db_path: Path,
        repo_id: str,
        arm_polarity: PolarityArm = "anchored_mixed",
    ):
        self.git = GitOracle(repo_root)
        self.store = ObeliskStore(db_path, repo_id, self.git)
        self.arm_polarity: PolarityArm = arm_polarity
        self.telemetry: List[TelemetryRecord] = []

    def turn0_signpost_index(self) -> str:
        return build_signpost_index(self.store, self.git, self.arm_polarity)

    def ask_project_memory(
        self,
        question: str,
        touched_paths: Sequence[str],
        aux_step_fn: AuxStepFn,
        recent_error: Optional[str] = None,
    ) -> GateDecision:
        """Stage 1+2+3: Invoke bounded 3-step Auxiliary Memory Agent and verify output."""
        mode: InvocationMode = "reactive" if recent_error else "proactive"
        observed_ids: Set[str] = set()
        transcript: List[Dict[str, Any]] = [
            {
                "role": "system_context",
                "arm_polarity": self.arm_polarity,
                "question": question,
                "touched_paths": list(touched_paths),
                "recent_error": recent_error,
                "branch": self.git.current_branch(),
            }
        ]

        abstained = False
        abstain_reason: Optional[str] = None
        submitted_cards: List[MemoryCard] = []
        steps_used = 0

        for step in range(1, MAX_AUX_STEPS + 1):
            steps_used = step
            allowed = sorted(TERMINAL_TOOLS) if step == MAX_AUX_STEPS else sorted(READ_ONLY_TOOLS | TERMINAL_TOOLS)
            calls = aux_step_fn(step, allowed, transcript)

            if not calls:
                abstained = True
                abstain_reason = "empty_aux_action"
                break

            illegal = [c.get("tool") for c in calls if c.get("tool") not in allowed]
            if illegal:
                abstained = True
                abstain_reason = f"fsm_tool_mask_violation:{','.join(map(str, illegal))}"
                break

            terminal = [c for c in calls if c.get("tool") in TERMINAL_TOOLS]
            if terminal:
                term_call = terminal[0]
                if term_call["tool"] == "abstain":
                    abstained = True
                    abstain_reason = str(term_call.get("args", {}).get("reason", "aux_abstained"))
                else:
                    raw_cards = term_call.get("args", {}).get("cards", [])
                    for rc in raw_cards:
                        submitted_cards.append(
                            MemoryCard(
                                polarity=str(rc.get("polarity", "negative")),
                                anchor_path=str(rc.get("anchor_path", "")),
                                anchor_symbol=rc.get("anchor_symbol"),
                                executable_check=str(rc.get("executable_check", "")),
                                note=str(rc.get("note", "")),
                                evidence_event_id=str(rc.get("evidence_event_id", "")),
                            )
                        )
                break

            step_results: List[Dict[str, Any]] = []
            for call in calls[:MAX_READ_CALLS_PER_STEP]:
                tool_name = call["tool"]
                args = call.get("args", {})
                if tool_name == "obelisk_search":
                    pol = "negative" if self.arm_polarity == "negative_only" else (
                        "positive" if self.arm_polarity == "positive_only" else None
                    )
                    hits = self.store.fetch_causal_events(
                        polarity_filter=pol,
                        path_prefix=args.get("path_prefix"),
                        query=args.get("query"),
                        limit=min(int(args.get("limit", 8)), 12),
                    )
                    step_results.append(
                        {
                            "tool": tool_name,
                            "hits": [
                                {
                                    "event_id": h.event_id,
                                    "polarity": h.polarity,
                                    "commit_sha": h.commit_sha[:8],
                                    "anchor_paths": list(h.anchor_paths),
                                    "summary": h.summary,
                                }
                                for h in hits
                            ],
                        }
                    )
                elif tool_name == "obelisk_read_span":
                    eid = str(args.get("event_id", ""))
                    max_chars = min(int(args.get("max_chars", 1200)), 2000)
                    evt = self.store.get_causal_event(eid)
                    if evt is not None:
                        observed_ids.add(evt.event_id)
                        step_results.append(
                            {
                                "tool": tool_name,
                                "event_id": evt.event_id,
                                "polarity": evt.polarity,
                                "command": evt.command,
                                "exit_code": evt.exit_code,
                                "anchor_paths": list(evt.anchor_paths),
                                "anchor_symbols": list(evt.anchor_symbols),
                                "content": evt.content[:max_chars],
                            }
                        )
                    else:
                        step_results.append({"tool": tool_name, "event_id": eid, "error": "not_found_or_non_causal"})
                elif tool_name == "repo_peek_symbols":
                    rel_path = str(args.get("path", ""))
                    syms = self.git.list_python_symbols(rel_path) if self.git.path_exists(rel_path) else []
                    step_results.append({"tool": tool_name, "path": rel_path, "symbols": syms})

            transcript.append({"role": "tool_results", "step": step, "results": step_results})

        if abstained:
            decision = GateDecision(rendered_text="", rendered_tokens=0)
        else:
            decision = verify_cards(
                candidate_cards=submitted_cards,
                observed_ids=observed_ids,
                store=self.store,
                git=self.git,
                arm_polarity=self.arm_polarity,
            )

        self.telemetry.append(
            TelemetryRecord(
                mode=mode,
                arm_polarity=self.arm_polarity,
                question=question,
                touched_paths=list(touched_paths),
                recent_error=recent_error,
                aux_steps_used=steps_used,
                observed_event_ids=sorted(observed_ids),
                accepted_count=len(decision.accepted),
                dropped_reasons=[d["reason"] for d in decision.dropped],
                abstained=abstained,
                abstain_reason=abstain_reason,
                response_tokens=decision.rendered_tokens,
            )
        )
        return decision

    def export_telemetry_json(self) -> str:
        return json.dumps([asdict(r) for r in self.telemetry], indent=2)
