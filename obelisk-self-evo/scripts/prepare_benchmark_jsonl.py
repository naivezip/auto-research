#!/usr/bin/env python3
"""Convert MemDev-Bench or SWE-bench Lite/Verified exports into TraceGate M2/M3 JSONL format.

Supports lightweight repository slicing (e.g., 2-3 pure-Python repos for laptop runs or
full 12-repo Python subset on a CPU server) and produces:
  1. Stratified evaluation tasks JSONL compatible with `scripts/run_m2_m3_m4_harness.py`.
  2. Optional seed history JSONL (`--history-out`) for bootstrapping `tracegate_m2.sqlite`.

Examples:
  # Convert SWE-bench Lite/Verified JSON/JSONL sliced to 3 lightweight Python repos
  python3 scripts/prepare_benchmark_jsonl.py \
    --source swe-bench \
    --input data/swe_bench_verified.jsonl \
    --repos pytest-dev/pytest,psf/requests,pallets/flask \
    --repo-root /data/repos \
    --max-tasks 60 \
    --output data/memdev_stratified_60.jsonl

  # Convert MemDev-Bench export JSON/JSONL
  python3 scripts/prepare_benchmark_jsonl.py \
    --source memdev-bench \
    --input data/memdev_bench.jsonl \
    --repo-root /data/repos \
    --max-tasks 120 \
    --output data/memdev_stratified_120.jsonl
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

_DIFF_FILE_RE = re.compile(r"^\+\+\+ b/(.+)$", re.MULTILINE)


def extract_files_from_patch(patch: str) -> list[str]:
    files: list[str] = []
    for match in _DIFF_FILE_RE.findall(patch or ""):
        cleaned = match.strip()
        if cleaned and cleaned != "/dev/null" and cleaned not in files:
            files.append(cleaned)
    return files


def load_records(path: Path) -> list[dict[str, Any]]:
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    if text.startswith("["):
        return list(json.loads(text))
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def infer_verify_cmd(repo: str, test_patch: str) -> str:
    test_files = extract_files_from_patch(test_patch)
    py_tests = [f for f in test_files if f.endswith(".py")]
    if py_tests:
        return f"pytest {' '.join(py_tests[:3])} -q"
    if "django" in repo.lower():
        return "python3 tests/runtests.py"
    return "pytest -q"


def convert_swe_bench(
    rows: list[dict[str, Any]],
    *,
    repos: set[str] | None,
    repo_root: Path | None,
    max_tasks: int,
) -> list[dict[str, Any]]:
    filtered = [r for r in rows if not repos or r.get("repo") in repos]
    # Sort chronologically by created_at (fallback: instance_id) to preserve temporal validity.
    filtered.sort(key=lambda r: (str(r.get("created_at", "")), str(r.get("instance_id", ""))))

    seen_files_by_repo: dict[str, set[str]] = {}
    out: list[dict[str, Any]] = []

    for row in filtered[:max_tasks]:
        repo = str(row.get("repo", "unknown/repo"))
        tid = str(row.get("instance_id") or row.get("task_id") or f"task_{len(out)}")
        patch_files = extract_files_from_patch(str(row.get("patch", "")))
        primary_file = patch_files[0] if patch_files else repo.split("/")[-1]

        prev_seen = seen_files_by_repo.setdefault(repo, set())
        overlap = [f for f in patch_files if f in prev_seen]
        if overlap:
            stratum = "high_relevance_drifted"
        elif prev_seen:
            stratum = "distractor"
        else:
            stratum = "high_relevance_fresh"
        prev_seen.update(patch_files)

        verify_cmd = str(row.get("verify_cmd") or infer_verify_cmd(repo, str(row.get("test_patch", ""))))
        repo_dir = str((repo_root / repo.replace("/", "__")).resolve()) if repo_root else None

        task: dict[str, Any] = {
            "task_id": tid,
            "repo": repo,
            "base_commit": row.get("base_commit"),
            "stratum": stratum,
            "issue": str(row.get("problem_statement") or row.get("issue") or ""),
            "failing_cmd": verify_cmd,
            "error_output": str(row.get("error_output") or row.get("hints_text") or ""),
            "target_scope": primary_file,
            "verify_cmd": verify_cmd,
        }
        if repo_dir:
            task["repo_path"] = repo_dir
        if overlap:
            task["changed_files"] = overlap
        out.append(task)
    return out


def convert_memdev_bench(
    rows: list[dict[str, Any]],
    *,
    repos: set[str] | None,
    repo_root: Path | None,
    max_tasks: int,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for row in rows:
        repo = str(row.get("repo", "unknown/repo"))
        if repos and repo not in repos:
            continue
        if len(out) >= max_tasks:
            break

        tid = str(row.get("task_id") or row.get("instance_id") or f"memdev_{len(out)}")
        relevance = str(row.get("relevance") or row.get("scenario") or "").lower()
        drifted_files = list(row.get("changed_files") or row.get("drifted_files") or [])

        if "unrelated" in relevance or "noisy" in relevance or "distractor" in relevance:
            stratum = "distractor"
        elif drifted_files or "drift" in relevance:
            stratum = "high_relevance_drifted"
        else:
            stratum = "high_relevance_fresh"

        patch_files = extract_files_from_patch(str(row.get("patch", "")))
        target_scope = str(row.get("target_scope") or (patch_files[0] if patch_files else repo.split("/")[-1]))
        verify_cmd = str(row.get("verify_cmd") or row.get("failing_cmd") or infer_verify_cmd(repo, str(row.get("test_patch", ""))))
        repo_dir = str((repo_root / repo.replace("/", "__")).resolve()) if repo_root else row.get("repo_path")

        task: dict[str, Any] = {
            "task_id": tid,
            "repo": repo,
            "base_commit": row.get("base_commit"),
            "stratum": stratum,
            "issue": str(row.get("issue") or row.get("problem_statement") or ""),
            "failing_cmd": str(row.get("failing_cmd") or verify_cmd),
            "error_output": str(row.get("error_output") or ""),
            "target_scope": target_scope,
            "verify_cmd": verify_cmd,
        }
        if repo_dir:
            task["repo_path"] = str(repo_dir)
        if drifted_files:
            task["changed_files"] = drifted_files
        out.append(task)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare MemDev-Bench / SWE-bench JSONL for TraceGate M2/M3")
    parser.add_argument("--source", choices=["swe-bench", "memdev-bench"], required=True)
    parser.add_argument("--input", type=Path, required=True, help="Raw JSON or JSONL export file")
    parser.add_argument("--repos", type=str, default="", help="Optional comma-separated repo filter (e.g. pytest-dev/pytest,psf/requests)")
    parser.add_argument("--repo-root", type=Path, default=None, help="Optional local directory containing cloned repos (<owner>__<repo>)")
    parser.add_argument("--max-tasks", type=int, default=120)
    parser.add_argument("--output", type=Path, required=True, help="Output stratified JSONL file")
    args = parser.parse_args()

    repos = {r.strip() for r in args.repos.split(",") if r.strip()} or None
    rows = load_records(args.input)
    if args.source == "swe-bench":
        tasks = convert_swe_bench(rows, repos=repos, repo_root=args.repo_root, max_tasks=args.max_tasks)
    else:
        tasks = convert_memdev_bench(rows, repos=repos, repo_root=args.repo_root, max_tasks=args.max_tasks)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(json.dumps(t, ensure_ascii=False) for t in tasks) + ("\n" if tasks else ""), encoding="utf-8")

    strata_counts: dict[str, int] = {}
    for t in tasks:
        strata_counts[t["stratum"]] = strata_counts.get(t["stratum"], 0) + 1
    print(json.dumps({"converted": len(tasks), "strata": strata_counts, "output": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
