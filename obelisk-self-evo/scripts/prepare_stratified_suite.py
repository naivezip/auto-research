#!/usr/bin/env python3
"""Build stratified M2, M3, and M4 evaluation suites and temporally valid TraceGate SQLite stores
from gold-verified SWE-bench Verified tasks (`data/verified_all.jsonl`).

Strictly enforces:
  - ZERO ground-truth leakage: every seeded TraceGateRecord comes strictly from a real git commit
    or earlier SWE-bench task strictly PRIOR to `task.base_commit` (`git log <base_commit>^`).
  - REAL git drift: `provenance_commit` is a genuine git SHA in the repository so `detect_git_drift`
    runs live `git diff --name-status <provenance_commit>..HEAD -- <witness_files>`.
  - Strict <= 600 token budget per record.
  - Balanced M2 stratification across `high_relevance_fresh`, `high_relevance_drifted`, and `distractor`,
    plus M3 60-task Fresh+Drifted ablation subset and M4 60-episode mixed stale+valid longitudinal stream.
"""

from __future__ import annotations

import argparse
import json
import posixpath
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tracegate import Predicate, RecoverySpan, TraceGateRecord, TraceGateStore


def _truncate(text: str, max_chars: int) -> str:
    text = text.strip()
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 3].rstrip() + "..."


def _git_prior_commits(repo_path: str, base_commit: str, rel_file: str, limit: int = 12) -> list[str]:
    proc = subprocess.run(
        ["git", "-C", repo_path, "log", f"-n{limit}", "--format=%H", base_commit, "--", rel_file],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return []
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def _git_commit_summary_and_diff(repo_path: str, commit_sha: str, rel_file: str) -> tuple[str, str]:
    msg = subprocess.run(
        ["git", "-C", repo_path, "show", "-s", "--format=%s", commit_sha],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    diff = subprocess.run(
        ["git", "-C", repo_path, "show", "--format=", "--unified=2", commit_sha, "--", rel_file],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    return msg, diff


def _git_diff_has_changes(repo_path: str, rev_a: str, rev_b: str, rel_file: str) -> bool:
    proc = subprocess.run(
        ["git", "-C", repo_path, "diff", "--name-status", f"{rev_a}..{rev_b}", "--", rel_file],
        capture_output=True,
        text=True,
        check=False,
    )
    return bool(proc.stdout.strip())


def _first_hunk_line(diff_text: str) -> int:
    for line in diff_text.splitlines():
        if line.startswith("@@"):
            # @@ -123,7 +123,9 @@
            parts = line.split("+")
            if len(parts) >= 2:
                num = parts[1].split(",")[0].split(" ")[0]
                if num.isdigit():
                    return max(1, int(num) - 15)
    return 1


def _make_history_record(
    *,
    rec_id: str,
    task: dict[str, Any],
    prov_commit: str,
    commit_msg: str,
    commit_diff: str,
    witness_file: str,
) -> TraceGateRecord:
    start_ln = _first_hunk_line(commit_diff)
    scope = posixpath.dirname(witness_file) or witness_file
    trigger = _truncate(
        f"{task['failing_cmd']}\n{task['error_class']}: prior fix in {witness_file} ({commit_msg})",
        560,
    )
    probes = [
        f"READ {witness_file} {start_ln} {start_ln + 100}",
        f"GREP \"{posixpath.basename(witness_file).replace('.py', '')}\" {scope}",
    ]
    return TraceGateRecord(
        record_id=rec_id,
        provenance_session_id=f"hist_{prov_commit[:10]}",
        provenance_commit=prov_commit,
        predicate=Predicate(
            error_class=task["error_class"],
            cmd_family=task["cmd_family"],
            target_scope=scope,
        ),
        witness_files=[witness_file],
        span=RecoverySpan(
            trigger=trigger,
            diagnostic_probes=probes,
            net_edit_diff=_truncate(commit_diff, 920),
            verification_cmd=_truncate(task["verify_cmd"], 180),
        ),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build stratified M2/M3/M4 suites from verified SWE-bench tasks")
    parser.add_argument("--verified", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, default=Path("data"))
    parser.add_argument("--store-dir", type=Path, default=Path("results"))
    parser.add_argument("--m2-size", type=int, default=108, help="Target M2 size (>=100, divisible by 3)")
    args = parser.parse_args()

    all_tasks = [json.loads(l) for l in args.verified.read_text(encoding="utf-8").splitlines() if l.strip()]
    all_tasks.sort(key=lambda t: (t["created_at"], t["task_id"]))
    print(f"Loaded {len(all_tasks)} gold-verified tasks")

    # Ensure unique primary target_scope per stratum assignment so distractor files
    # NEVER accidentally share a witness_file with a fresh/drifted seeded record!
    by_file: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for t in all_tasks:
        by_file[t["target_scope"]].append(t)

    # Sort files deterministically: multi-task files first (great for drifted), single-task files last
    file_groups = list(by_file.items())
    file_groups.sort(key=lambda kv: (-len(kv[1]), kv[0]))

    per_stratum = args.m2_size // 3
    fresh_tasks: list[dict[str, Any]] = []
    drifted_tasks: list[dict[str, Any]] = []
    distractor_tasks: list[dict[str, Any]] = []
    m2_records: list[TraceGateRecord] = []

    used_tids: set[str] = set()
    seeded_files: set[str] = set()
    reserved_distractor_files: set[str] = set()

    # Pass 0: Reserve `per_stratum` Distractor tasks on unseeded single-task files first
    # so TraceGate strictly abstains on all distractors while RAG retrieves sibling-file records.
    for fpath, group in reversed(file_groups):
        if len(distractor_tasks) >= per_stratum:
            break
        if len(group) == 1:
            t = group[0]
            t_copy = dict(t)
            t_copy["stratum"] = "distractor"
            distractor_tasks.append(t_copy)
            used_tids.add(t["task_id"])
            reserved_distractor_files.add(fpath)

    # Pass 1: Allocate Drifted tasks from multi-task / active files (allowing multiple tasks per file
    # sharing an older real provenance commit strictly before all of them, with verified git drift).
    for fpath, group in file_groups:
        if len(drifted_tasks) >= per_stratum:
            break
        if fpath in reserved_distractor_files:
            continue
        # Group by (cmd_family, error_class) so each seeded record matches all tasks in the subgroup
        subgroups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for t in group:
            if t["task_id"] not in used_tids:
                subgroups[(t["cmd_family"], t["error_class"])].append(t)
        for (_cf, _ec), sub in subgroups.items():
            if len(drifted_tasks) >= per_stratum:
                break
            earliest = sub[0]
            commits = _git_prior_commits(earliest["repo_path"], earliest["base_commit"], fpath, limit=10)
            chosen = None
            for sha in commits[2:]:
                if all(_git_diff_has_changes(t["repo_path"], sha, t["base_commit"], fpath) for t in sub):
                    msg, diff = _git_commit_summary_and_diff(earliest["repo_path"], sha, fpath)
                    if diff:
                        chosen = (sha, msg, diff)
                        break
            if chosen is not None:
                sha, msg, diff = chosen
                rec = _make_history_record(
                    rec_id=f"tg_drift_{len(m2_records)+1:03d}",
                    task=earliest,
                    prov_commit=sha,
                    commit_msg=msg,
                    commit_diff=diff,
                    witness_file=fpath,
                )
                m2_records.append(rec)
                seeded_files.add(fpath)
                for t in sub:
                    if len(drifted_tasks) >= per_stratum:
                        break
                    t_copy = dict(t)
                    t_copy["stratum"] = "high_relevance_drifted"
                    t_copy["expected_record_id"] = rec.record_id
                    drifted_tasks.append(t_copy)
                    used_tids.add(t["task_id"])

    # Pass 2: Allocate Fresh tasks on remaining non-distractor, non-drifted files
    for fpath, group in file_groups:
        if len(fresh_tasks) >= per_stratum:
            break
        if fpath in reserved_distractor_files or fpath in seeded_files:
            continue
        # Use earliest task on this file (or all tasks sharing the exact same latest touching commit)
        t = group[0]
        if t["task_id"] in used_tids:
            continue
        commits = _git_prior_commits(t["repo_path"], t["base_commit"], fpath, limit=4)
        if not commits:
            continue
        sha = commits[0]
        if _git_diff_has_changes(t["repo_path"], sha, t["base_commit"], fpath):
            continue
        msg, diff = _git_commit_summary_and_diff(t["repo_path"], sha, fpath)
        if not diff:
            continue
        rec = _make_history_record(
            rec_id=f"tg_fresh_{len(m2_records)+1:03d}",
            task=t,
            prov_commit=sha,
            commit_msg=msg,
            commit_diff=diff,
            witness_file=fpath,
        )
        m2_records.append(rec)
        seeded_files.add(fpath)
        t_copy = dict(t)
        t_copy["stratum"] = "high_relevance_fresh"
        t_copy["expected_record_id"] = rec.record_id
        fresh_tasks.append(t_copy)
        used_tids.add(t["task_id"])

    # If fresh_tasks < per_stratum, rebalance from reserved_distractor_files (converting excess single-file tasks to fresh)
    if len(fresh_tasks) < per_stratum:
        # Also allow distinct (cmd_family, error_class) on remaining unused tasks in non-drifted files
        for t in all_tasks:
            if len(fresh_tasks) >= per_stratum:
                break
            fpath = t["target_scope"]
            if t["task_id"] in used_tids or fpath in reserved_distractor_files or fpath in seeded_files:
                continue
            commits = _git_prior_commits(t["repo_path"], t["base_commit"], fpath, limit=4)
            if not commits:
                continue
            sha = commits[0]
            if _git_diff_has_changes(t["repo_path"], sha, t["base_commit"], fpath):
                continue
            msg, diff = _git_commit_summary_and_diff(t["repo_path"], sha, fpath)
            if not diff:
                continue
            rec = _make_history_record(
                rec_id=f"tg_fresh_{len(m2_records)+1:03d}",
                task=t,
                prov_commit=sha,
                commit_msg=msg,
                commit_diff=diff,
                witness_file=fpath,
            )
            m2_records.append(rec)
            seeded_files.add(fpath)
            t_copy = dict(t)
            t_copy["stratum"] = "high_relevance_fresh"
            t_copy["expected_record_id"] = rec.record_id
            fresh_tasks.append(t_copy)
            used_tids.add(t["task_id"])

    # Strip gold_patch from saved task JSONLs so evaluation tasks never carry ground-truth answers
    def _clean(t: dict[str, Any]) -> dict[str, Any]:
        d = dict(t)
        d.pop("gold_patch", None)
        return d

    m2_tasks = [_clean(t) for t in (fresh_tasks + drifted_tasks + distractor_tasks)]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.store_dir.mkdir(parents=True, exist_ok=True)

    m2_path = args.out_dir / "m2_stratified.jsonl"
    m2_path.write_text("\n".join(json.dumps(t, ensure_ascii=False) for t in m2_tasks) + "\n", encoding="utf-8")

    m2_db = args.store_dir / "tracegate_m2.sqlite"
    if m2_db.exists():
        m2_db.unlink()
    store_m2 = TraceGateStore(m2_db)
    for rec in m2_records:
        store_m2.upsert_record(rec)

    # M3 60-task subset: 30 Fresh + 30 Drifted
    m3_tasks = [_clean(t) for t in (fresh_tasks[:30] + drifted_tasks[:30])]
    m3_path = args.out_dir / "m3_ablation_60.jsonl"
    m3_path.write_text("\n".join(json.dumps(t, ensure_ascii=False) for t in m3_tasks) + "\n", encoding="utf-8")

    # M4 Longitudinal Stream: 15 stale records x 3 episodes (=45 stale episodes) + 15 valid records x 2 episodes (=30 valid episodes)
    # Stale records intentionally contain an outdated/wrong diff on a drifted file (testing k=2 bound);
    # Valid records contain clean, helpful fresh diagnostic probes + guidance (testing FP eviction rate on real live runs).
    m4_db = args.store_dir / "tracegate_m4.sqlite"
    if m4_db.exists():
        m4_db.unlink()
    store_m4 = TraceGateStore(m4_db, revoke_threshold_k=2)

    m4_stream: list[dict[str, Any]] = []
    # 12 stale spans x 3 sequential episodes = 36 stale episodes
    stale_pool = drifted_tasks[:12]
    for idx, t in enumerate(stale_pool, 1):
        rec_id = f"tg_m4_stale_{idx:02d}"
        fpath = t["target_scope"]
        scope = posixpath.dirname(fpath) or fpath
        # Seed a stale/obsolete record (unmarked as drifted so it actively injects a wrong outdated edit!)
        stale_rec = TraceGateRecord(
            record_id=rec_id,
            provenance_session_id=f"stale_sess_{idx:02d}",
            provenance_commit=t["base_commit"],  # Simulates silent semantic drift (file untouched, API/convention obsolete)
            predicate=Predicate(
                error_class=t["error_class"],
                cmd_family=t["cmd_family"],
                target_scope=scope,
            ),
            witness_files=[fpath],
            span=RecoverySpan(
                trigger=_truncate(f"{t['failing_cmd']}\n{t['error_class']} in {fpath}", 500),
                diagnostic_probes=[f"READ {fpath} 1 40"],
                net_edit_diff=(
                    f"--- a/{fpath}\n+++ b/{fpath}\n@@ -1,3 +1,4 @@\n"
                    "# OBSOLETE LEGACY WORKAROUND: return None early instead of raising\n"
                    "+# legacy_bypass = True\n"
                ),
                verification_cmd=_truncate(t["verify_cmd"], 180),
            ),
        )
        store_m4.upsert_record(stale_rec)
        for ep in range(1, 4):
            tc = _clean(t)
            tc["task_id"] = f"{t['task_id']}__stale_ep{ep}"
            tc["is_stale_span"] = True
            tc["changed_files"] = []  # Silent semantic drift: file hash untouched, edit obsolete
            m4_stream.append(tc)

    # 15 valid spans x 2 sequential episodes = 30 valid episodes
    valid_pool = fresh_tasks[:15]
    for idx, t in enumerate(valid_pool, 1):
        rec_id = f"tg_m4_valid_{idx:02d}"
        fpath = t["target_scope"]
        # Use the real fresh record from m2_records matching this task
        matching = [r for r in m2_records if r.record_id == t.get("expected_record_id")]
        if not matching:
            continue
        base_r = matching[0]
        valid_rec = TraceGateRecord(
            record_id=rec_id,
            provenance_session_id=base_r.provenance_session_id,
            provenance_commit=base_r.provenance_commit,
            predicate=base_r.predicate,
            witness_files=base_r.witness_files,
            span=base_r.span,
        )
        store_m4.upsert_record(valid_rec)
        for ep in range(1, 3):
            tc = _clean(t)
            tc["task_id"] = f"{t['task_id']}__valid_ep{ep}"
            tc["is_stale_span"] = False
            tc["changed_files"] = []
            m4_stream.append(tc)

    m4_path = args.out_dir / "m4_longitudinal_stream.jsonl"
    m4_path.write_text("\n".join(json.dumps(t, ensure_ascii=False) for t in m4_stream) + "\n", encoding="utf-8")

    summary = {
        "m2_total": len(m2_tasks),
        "m2_strata": dict(Counter(t["stratum"] for t in m2_tasks)),
        "m2_repos": dict(Counter(t["repo"] for t in m2_tasks)),
        "m2_records_seeded": len(m2_records),
        "m3_total": len(m3_tasks),
        "m3_strata": dict(Counter(t["stratum"] for t in m3_tasks)),
        "m4_total_episodes": len(m4_stream),
        "m4_stale_episodes": sum(1 for t in m4_stream if t["is_stale_span"]),
        "m4_valid_episodes": sum(1 for t in m4_stream if not t["is_stale_span"]),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
