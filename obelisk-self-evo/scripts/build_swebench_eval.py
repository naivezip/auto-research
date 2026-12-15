#!/usr/bin/env python3
"""Verify real SWE-bench Verified tasks via FAIL->PASS gold execution and build stratified M2/M3/M4 suites.

Runs every candidate task in an isolated temporary git worktree at its exact `base_commit`:
  1. Applies `test_patch` and runs `verify_cmd` -> must FAIL (`exit_code != 0`), capturing real stderr `error_output`.
  2. Applies gold `patch` and re-runs `verify_cmd` -> must PASS (`exit_code == 0`).
Only 100% verified executable tasks enter the benchmark pool.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import threading
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tracegate import Predicate, RecoverySpan, TraceGateRecord, TraceGateStore
from tracegate.extractor import normalize_cmd_family, normalize_error_class
from tracegate.gate import detect_git_drift

_LOCK_MAP: dict[str, threading.Lock] = {}
_LOCK_GUARD = threading.Lock()


def _repo_lock(repo_dir: Path) -> threading.Lock:
    key = str(repo_dir.resolve())
    with _LOCK_GUARD:
        lk = _LOCK_MAP.get(key)
        if lk is None:
            lk = threading.Lock()
            _LOCK_MAP[key] = lk
        return lk


def extract_patch_files(patch: str) -> list[str]:
    files: list[str] = []
    for line in (patch or "").splitlines():
        if line.startswith("+++ b/"):
            f = line[6:].strip()
            if f and f != "/dev/null" and f not in files:
                files.append(f)
    return files


def build_verify_cmd(row: dict[str, Any]) -> str:
    repo = row["repo"]
    f2p = json.loads(row["FAIL_TO_PASS"]) if isinstance(row["FAIL_TO_PASS"], str) else list(row["FAIL_TO_PASS"])
    if repo == "django/django":
        labels: list[str] = []
        for item in f2p[:6]:
            m = re.match(r"^([^\s(]+)\s+\(([^)]+)\)$", item.strip())
            if m:
                method, mod_cls = m.group(1), m.group(2)
                labels.append(f"{mod_cls}.{method}")
            else:
                labels.append(item.strip())
        if not labels:
            tfiles = extract_patch_files(row["test_patch"])
            labels = [f.replace("tests/", "").replace(".py", "").replace("/", ".") for f in tfiles[:2]]
        return "python tests/runtests.py --verbosity 2 --settings=test_sqlite --parallel 1 " + " ".join(
            shlex.quote(lb) for lb in labels
        )
    nodes = f2p[:6]
    if not nodes:
        tfiles = [f for f in extract_patch_files(row["test_patch"]) if f.endswith(".py")]
        nodes = tfiles[:3]
    return "python -m pytest -q --tb=short " + " ".join(shlex.quote(n) for n in nodes)


def verify_single_task(row: dict[str, Any], repo_root: Path, python_bin: str) -> dict[str, Any] | None:
    repo = row["repo"]
    repo_dir = repo_root / repo.replace("/", "__")
    if not repo_dir.is_dir():
        return None
    if repo == "django/django" and row.get("version") not in ("3.2", "4.0", "4.1", "4.2", "5.0"):
        return None

    verify_cmd = build_verify_cmd(row)
    py_dir = os.path.dirname(os.path.abspath(python_bin))
    with tempfile.TemporaryDirectory(prefix="tg_verify_") as tmp:
        wt = Path(tmp) / "wt"
        with _repo_lock(repo_dir):
            add = subprocess.run(
                ["git", "-C", str(repo_dir), "worktree", "add", "--detach", str(wt), row["base_commit"]],
                capture_output=True,
                text=True,
                check=False,
            )
        if add.returncode != 0:
            return None
        try:
            ver_file = wt / "src" / "_pytest" / "_version.py"
            if (wt / "src" / "_pytest").is_dir() and not ver_file.exists():
                ver_file.write_text('version = "7.2.0"\nversion_tuple = (7, 2, 0)\n', encoding="utf-8")

            tp = subprocess.run(
                ["git", "-C", str(wt), "apply", "--whitespace=nowarn", "-"],
                input=row["test_patch"],
                capture_output=True,
                text=True,
                check=False,
            )
            if tp.returncode != 0:
                return None

            env = os.environ.copy()
            py_paths = [str(wt)]
            if (wt / "src").is_dir():
                py_paths.insert(0, str(wt / "src"))
            env["PYTHONPATH"] = os.pathsep.join(py_paths)
            env["PATH"] = py_dir + os.pathsep + env.get("PATH", "")

            r1 = subprocess.run(
                verify_cmd,
                cwd=str(wt),
                shell=True,
                env=env,
                capture_output=True,
                text=True,
                timeout=90,
                check=False,
            )
            if r1.returncode == 0:
                return None

            gp = subprocess.run(
                ["git", "-C", str(wt), "apply", "--whitespace=nowarn", "-"],
                input=row["patch"],
                capture_output=True,
                text=True,
                check=False,
            )
            if gp.returncode != 0:
                return None

            r2 = subprocess.run(
                verify_cmd,
                cwd=str(wt),
                shell=True,
                env=env,
                capture_output=True,
                text=True,
                timeout=90,
                check=False,
            )
            if r2.returncode != 0:
                return None

            err_out = (r1.stdout + "\n" + r1.stderr).strip()[-2500:]
            patch_files = extract_patch_files(row["patch"])
            if not patch_files:
                return None

            return {
                "task_id": row["instance_id"],
                "repo": repo,
                "version": row.get("version", ""),
                "created_at": row.get("created_at", ""),
                "base_commit": row["base_commit"],
                "repo_path": str(repo_dir.resolve()),
                "issue": row.get("problem_statement", ""),
                "failing_cmd": verify_cmd,
                "verify_cmd": verify_cmd,
                "error_output": err_out,
                "error_class": normalize_error_class(err_out),
                "cmd_family": normalize_cmd_family(verify_cmd),
                "target_scope": patch_files[0],
                "patch_files": patch_files,
                "gold_patch": row["patch"],
                "test_patch": row["test_patch"],
                "difficulty": row.get("difficulty", ""),
            }
        except (subprocess.TimeoutExpired, OSError):
            return None
        finally:
            with _repo_lock(repo_dir):
                subprocess.run(
                    ["git", "-C", str(repo_dir), "worktree", "remove", "--force", str(wt)],
                    capture_output=True,
                    text=True,
                    check=False,
                )


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify real SWE-bench Verified tasks on Jetson")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--python-bin", type=str, default=sys.executable)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    rows = [json.loads(l) for l in args.input.read_text(encoding="utf-8").splitlines() if l.strip()]
    available = {p.name.replace("__", "/") for p in args.repo_root.iterdir() if p.is_dir()}
    candidates = [r for r in rows if r["repo"] in available]
    print(f"Found {len(candidates)} candidate tasks across repos: {sorted(available)}", flush=True)

    verified: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(verify_single_task, r, args.repo_root, args.python_bin) for r in candidates]
        for idx, fut in enumerate(concurrent.futures.as_completed(futs), 1):
            res = fut.result()
            if res is not None:
                verified.append(res)
            if idx % 20 == 0 or idx == len(candidates):
                print(f"  Checked {idx}/{len(candidates)} -> {len(verified)} verified FAIL->PASS", flush=True)

    verified.sort(key=lambda t: (t["created_at"], t["task_id"]))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(json.dumps(t, ensure_ascii=False) for t in verified) + "\n", encoding="utf-8")

    # Inspect natural overlap stats (strictly chronological H.created_at < T.created_at)
    by_repo = Counter(t["repo"] for t in verified)
    by_ec = Counter(t["error_class"] for t in verified)
    seen_key: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    nat_fresh = nat_drifted = nat_distractor = 0
    for t in verified:
        matched_prior = None
        for f in t["patch_files"]:
            priors = seen_key.get((t["cmd_family"], t["error_class"], f))
            if priors:
                matched_prior = (priors[-1], f)
                break
        if matched_prior is not None:
            prior_t, shared_f = matched_prior
            proc = subprocess.run(
                ["git", "-C", t["repo_path"], "diff", "--name-status", f"{prior_t['base_commit']}..{t['base_commit']}", "--", shared_f],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.stdout.strip():
                nat_drifted += 1
            else:
                nat_fresh += 1
        else:
            nat_distractor += 1
        for f in t["patch_files"]:
            seen_key[(t["cmd_family"], t["error_class"], f)].append(t)

    summary = {
        "total_verified": len(verified),
        "by_repo": dict(by_repo),
        "top_error_classes": by_ec.most_common(12),
        "natural_strict_chronological_pairs": {
            "fresh_same_file_same_ec": nat_fresh,
            "drifted_same_file_same_ec": nat_drifted,
            "distractor_or_first_seen": nat_distractor,
        },
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
