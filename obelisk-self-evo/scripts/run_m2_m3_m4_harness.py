#!/usr/bin/env python3
"""Unified M2 / M3 / M4 Evaluation Harness for TraceGate (MemDev-Bench Stratified).

Implements EXPERIMENT_PLAN.md Blocks 2, 3, and 4 with strict ARIS integrity:
  - Block 2 (M2 Main 2x2): 6 arms under identical Lazy (Failure/Hotspot) timing:
      cell_0_stateless, cell_1_1_rag_prose, cell_1_2_rag_span,
      cell_2_1_pred_prose, cell_2_2_tracegate, cross_session_scroll
  - Block 3 (M3 1D Ablations):
      - m3_drift:   m3_drift_no_check, m3_drift_binary_delete, m3_drift_llm_judge, m3_drift_edit_stripping
      - m3_timing:  m3_timing_ambient vs cell_2_2_tracegate (lazy)
      - m3_fallback: cell_2_2_tracegate (strict) vs m3_fallback_fts5
  - Block 4 (M4 Longitudinal Revocation):
      Sequential multi-task repository stream tracking repeat failures per stale span
      and false-positive eviction rate under k=2 distinct-episode revocation.

Supports:
  - `--dry-run`: $0 zero-LLM routing, token-parity, and drift-rate verification.
  - `--backend ollama` ($0 local GPU) or `--backend openai` (OpenAI / DeepSeek / OpenRouter).
  - Resumable JSONL checkpointing (`--checkpoint`) and real test-command verification
    when `verify_cmd` and `repo_path` are present on tasks.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tracegate import (
    TraceGateStore,
    extract_records_from_events,
    list_session_ids,
    load_session_events,
    normalize_cmd_family,
    normalize_error_class,
)
from tracegate.baselines import ArmDecision, evaluate_arm

SUITE_ARMS: dict[str, list[str]] = {
    "m2": [
        "cell_0_stateless",
        "cell_1_1_rag_prose",
        "cell_1_2_rag_span",
        "cell_2_1_pred_prose",
        "cell_2_2_tracegate",
        "cross_session_scroll",
    ],
    "m3_drift": [
        "m3_drift_no_check",
        "m3_drift_binary_delete",
        "m3_drift_llm_judge",
        "m3_drift_edit_stripping",
    ],
    "m3_timing": [
        "m3_timing_ambient",
        "cell_2_2_tracegate",
    ],
    "m3_fallback": [
        "cell_2_2_tracegate",
        "m3_fallback_fts5",
    ],
}


def call_llm(
    backend: str,
    model: str,
    prompt: str,
    *,
    base_url: str | None = None,
    max_tokens: int = 4096,
    temperature: float = 0.0,
) -> dict[str, Any]:
    """Call local Ollama or OpenAI-compatible API, recording finish_reason to catch truncation."""
    t0 = time.monotonic()
    if backend == "ollama":
        url = (base_url or "http://127.0.0.1:11434").rstrip("/") + "/api/generate"
        payload = json.dumps(
            {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": temperature, "num_predict": max_tokens},
            }
        ).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=240) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return {
            "text": data.get("response", ""),
            "prompt_tokens": int(data.get("prompt_eval_count", len(prompt) // 4)),
            "completion_tokens": int(data.get("eval_count", 0)),
            "finish_reason": data.get("done_reason", "stop"),
            "latency_s": round(time.monotonic() - t0, 3),
        }

    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is required when using --backend openai")
    url = (base_url or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
    payload = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(req, timeout=240) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    choice = data["choices"][0]
    usage = data.get("usage", {})
    return {
        "text": choice["message"].get("content", ""),
        "prompt_tokens": int(usage.get("prompt_tokens", len(prompt) // 4)),
        "completion_tokens": int(usage.get("completion_tokens", 0)),
        "finish_reason": choice.get("finish_reason", "unknown"),
        "latency_s": round(time.monotonic() - t0, 3),
    }


def make_llm_diff_judge(backend: str, model: str, base_url: str | None) -> Any:
    """Build a claim-relative LLM diff judge (arXiv:2609.25130 style) for M3 drift ablation."""

    def _judge(record: Any, drifted_files: list[str]) -> bool:
        prompt = (
            "You are a code-change applicability judge. Determine whether the historical recovery "
            "edit below is STILL VALID despite the witness files having changed.\n"
            f"Drifted files: {', '.join(drifted_files)}\n"
            f"Historical Trigger:\n{record.span.trigger}\n"
            f"Historical Edit:\n{record.span.net_edit_diff}\n"
            "Reply strictly with VALID or INVALID."
        )
        out = call_llm(backend, model, prompt, base_url=base_url, max_tokens=16, temperature=0.0)
        return "VALID" in out["text"].upper() and "INVALID" not in out["text"].upper()

    return _judge


def verify_patch_in_git_worktree(repo_path: str | Path, patch_text: str, verify_cmd: str) -> dict[str, Any]:
    """Apply a unified diff inside an isolated temporary git worktree and run verify_cmd."""
    repo = Path(repo_path).resolve()
    with tempfile.TemporaryDirectory(prefix="tg_eval_") as tmp:
        wt = Path(tmp) / "worktree"
        add_proc = subprocess.run(
            ["git", "-C", str(repo), "worktree", "add", "--detach", str(wt), "HEAD"],
            capture_output=True,
            text=True,
            check=False,
        )
        if add_proc.returncode != 0:
            return {"applied": False, "resolved": False, "error_output": add_proc.stderr}
        try:
            apply_proc = subprocess.run(
                ["git", "-C", str(wt), "apply", "--whitespace=nowarn", "-"],
                input=patch_text,
                capture_output=True,
                text=True,
                check=False,
            )
            if apply_proc.returncode != 0:
                return {
                    "applied": False,
                    "resolved": False,
                    "error_output": apply_proc.stderr.strip(),
                }
            test_proc = subprocess.run(
                verify_cmd,
                cwd=str(wt),
                shell=True,
                capture_output=True,
                text=True,
                timeout=180,
                check=False,
            )
            combined = (test_proc.stdout + "\n" + test_proc.stderr).strip()
            return {
                "applied": True,
                "resolved": test_proc.returncode == 0,
                "exit_code": test_proc.returncode,
                "error_output": combined[-2000:],
            }
        finally:
            subprocess.run(
                ["git", "-C", str(repo), "worktree", "remove", "--force", str(wt)],
                capture_output=True,
                text=True,
                check=False,
            )


def extract_unified_diff(response_text: str) -> str:
    """Extract a ```diff fenced block if present, otherwise return raw text."""
    if "```diff" in response_text:
        after = response_text.split("```diff", 1)[1]
        return after.split("```", 1)[0].strip() + "\n"
    if "```" in response_text:
        after = response_text.split("```", 1)[1]
        return after.split("```", 1)[0].strip() + "\n"
    return response_text.strip() + "\n"


def ingest_obelisk_db(obelisk_db: Path, store: TraceGateStore, project: str | None = None) -> int:
    count = 0
    for sid in list_session_ids(obelisk_db, project=project, limit=2000):
        events = load_session_events(obelisk_db, sid)
        for rec in extract_records_from_events(events):
            store.upsert_record(rec)
            count += 1
    return count


def load_checkpoint(path: Path | None) -> dict[tuple[str, str], dict[str, Any]]:
    done: dict[tuple[str, str], dict[str, Any]] = {}
    if path is None or not path.exists():
        return done
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        done[(row["task_id"], row["arm"])] = row
    return done


def append_checkpoint(path: Path | None, row: dict[str, Any]) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def run_suite_dry_diagnostics(
    arms: list[str],
    tasks: list[dict[str, Any]],
    store: TraceGateStore,
) -> dict[str, Any]:
    """Zero-LLM routing, token-parity, and drift-rate diagnostic across all requested arms."""
    records = store.list_active_records()
    summary: dict[str, Any] = {}
    for arm in arms:
        per_stratum: dict[str, dict[str, int]] = {}
        token_samples: list[int] = []
        gating_llm_calls = 0
        for task in tasks:
            stratum = task.get("stratum", "high_relevance_fresh")
            bucket = per_stratum.setdefault(stratum, {"total": 0, "triggered": 0, "drifted": 0, "abstain": 0})
            bucket["total"] += 1
            query_text = " ".join(
                [
                    task.get("issue", ""),
                    task.get("failing_cmd", ""),
                    task.get("error_output", ""),
                    task.get("target_scope", ""),
                ]
            )
            dec: ArmDecision = evaluate_arm(
                arm,
                records,
                error_class=normalize_error_class(task.get("error_output", "")),
                cmd_family=normalize_cmd_family(task.get("failing_cmd", "")),
                current_scope=task.get("target_scope", ""),
                query_text=query_text,
                repo_path=task.get("repo_path"),
                changed_files_override=set(task["changed_files"]) if "changed_files" in task else None,
            )
            gating_llm_calls += dec.gating_llm_calls
            if dec.status == "ABSTAIN":
                bucket["abstain"] += 1
            else:
                bucket["triggered"] += 1
                token_samples.append(dec.estimated_tokens)
                if dec.drifted_files:
                    bucket["drifted"] += 1
        summary[arm] = {
            "strata": per_stratum,
            "mean_hydrated_tokens": round(sum(token_samples) / len(token_samples), 1) if token_samples else 0.0,
            "max_hydrated_tokens": max(token_samples) if token_samples else 0,
            "gating_llm_calls": gating_llm_calls,
        }
    return summary


def run_m4_longitudinal(
    tasks: list[dict[str, Any]],
    store: TraceGateStore,
    *,
    dry_run: bool,
) -> dict[str, Any]:
    """Block 4 (M4): Sequential multi-task stream measuring repeat-failure bound and FP evictions.

    Each task may carry `simulated_rerun_error` (for deterministic dry-run verification) or
    real execution logs when paired with live runs.
    """
    injections_per_record: dict[str, int] = {}
    revoked_records: list[str] = []
    false_positive_evictions: list[str] = []
    trace: list[dict[str, Any]] = []

    for idx, task in enumerate(tasks):
        episode_id = str(task.get("task_id", f"ep_{idx}"))
        records = store.list_active_records()
        query_text = " ".join([task.get("issue", ""), task.get("failing_cmd", ""), task.get("error_output", "")])
        dec = evaluate_arm(
            "cell_2_2_tracegate",
            records,
            error_class=normalize_error_class(task.get("error_output", "")),
            cmd_family=normalize_cmd_family(task.get("failing_cmd", "")),
            current_scope=task.get("target_scope", ""),
            query_text=query_text,
            repo_path=task.get("repo_path"),
            changed_files_override=set(task["changed_files"]) if "changed_files" in task else None,
        )
        revoked = False
        if dec.record_id is not None and dec.status != "ABSTAIN":
            injections_per_record[dec.record_id] = injections_per_record.get(dec.record_id, 0) + 1
            store.mark_episode_injected(dec.record_id, episode_id)
            store.mark_episode_edit(dec.record_id, episode_id)
            rerun_err = task.get("post_edit_rerun_error") if dry_run else task.get("observed_rerun_error")
            revoked = store.record_cmd_rerun(dec.record_id, episode_id, rerun_err)
            if revoked:
                revoked_records.append(dec.record_id)
                if not task.get("is_stale_span", True):
                    false_positive_evictions.append(dec.record_id)

        trace.append(
            {
                "episode_id": episode_id,
                "gate_status": dec.status,
                "record_id": dec.record_id,
                "revoked_after_episode": revoked,
            }
        )

    max_inj = max(injections_per_record.values()) if injections_per_record else 0
    return {
        "eval_type": "dry_run_deterministic" if dry_run else "live_longitudinal_stream",
        "total_episodes": len(tasks),
        "injections_per_record": injections_per_record,
        "max_injections_per_record": max_inj,
        "revoked_records": revoked_records,
        "false_positive_evictions": false_positive_evictions,
        "trace": trace,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="TraceGate M2/M3/M4 Evaluation Harness")
    parser.add_argument("--suite", choices=["m2", "m3_drift", "m3_timing", "m3_fallback", "m4_longitudinal", "all"], default="m2")
    parser.add_argument("--tasks", type=Path, required=True, help="Stratified MemDev-Bench JSONL file")
    parser.add_argument("--obelisk-db", type=Path, default=None, help="Optional Obelisk SQLite DB to ingest")
    parser.add_argument("--store-db", type=Path, default=Path("tracegate_m2.sqlite"))
    parser.add_argument("--project", type=str, default=None)
    parser.add_argument("--dry-run", action="store_true", help="$0 deterministic diagnostic pass")
    parser.add_argument("--backend", choices=["ollama", "openai"], default="ollama")
    parser.add_argument("--model", type=str, default="qwen2.5-coder:7b")
    parser.add_argument("--base-url", type=str, default=None)
    parser.add_argument("--max-tokens", type=int, default=4096)
    parser.add_argument("--checkpoint", type=Path, default=None, help="Resumable JSONL checkpoint path")
    parser.add_argument("--output", type=Path, required=True, help="Output JSON report path")
    args = parser.parse_args()

    store = TraceGateStore(args.store_db)
    ingested = ingest_obelisk_db(args.obelisk_db, store, project=args.project) if args.obelisk_db else 0
    tasks = [json.loads(line) for line in args.tasks.read_text(encoding="utf-8").splitlines() if line.strip()]

    if args.suite == "m4_longitudinal":
        m4_report = run_m4_longitudinal(tasks, store, dry_run=args.dry_run)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(m4_report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({k: v for k, v in m4_report.items() if k != "trace"}, indent=2))
        return

    arms = (
        sorted({a for v in SUITE_ARMS.values() for a in v})
        if args.suite == "all"
        else SUITE_ARMS[args.suite]
    )
    diag = run_suite_dry_diagnostics(arms, tasks, store)

    report: dict[str, Any] = {
        "suite": args.suite,
        "mode": "dry_run_zero_llm" if args.dry_run else f"{args.backend}:{args.model}",
        "eval_type": "dry_run_diagnostics" if args.dry_run else "live_memdev_benchmark",
        "ingested_records": ingested,
        "n_tasks": len(tasks),
        "arms": arms,
        "diagnostics": diag,
    }

    if not args.dry_run:
        records = store.list_active_records()
        done = load_checkpoint(args.checkpoint)
        judge_fn = make_llm_diff_judge(args.backend, args.model, args.base_url)
        runs: list[dict[str, Any]] = []

        for task in tasks:
            tid = str(task["task_id"])
            query_text = " ".join(
                [
                    task.get("issue", ""),
                    task.get("failing_cmd", ""),
                    task.get("error_output", ""),
                    task.get("target_scope", ""),
                ]
            )
            base_prompt = (
                f"Issue:\n{task.get('issue', '')}\n\n"
                f"Failing Command: {task.get('failing_cmd', '')}\n"
                f"Error Output:\n{task.get('error_output', '')}\n\n"
                "Return a minimal unified git diff inside a ```diff code block that fixes the issue."
            )
            for arm in arms:
                if (tid, arm) in done:
                    runs.append(done[(tid, arm)])
                    continue
                dec = evaluate_arm(
                    arm,
                    records,
                    error_class=normalize_error_class(task.get("error_output", "")),
                    cmd_family=normalize_cmd_family(task.get("failing_cmd", "")),
                    current_scope=task.get("target_scope", ""),
                    query_text=query_text,
                    repo_path=task.get("repo_path"),
                    changed_files_override=set(task["changed_files"]) if "changed_files" in task else None,
                    llm_diff_judge_fn=judge_fn if arm == "m3_drift_llm_judge" else None,
                )
                full_prompt = f"{dec.hydrated_prompt}\n\n{base_prompt}" if dec.hydrated_prompt else base_prompt
                llm_out = call_llm(
                    args.backend,
                    args.model,
                    full_prompt,
                    base_url=args.base_url,
                    max_tokens=args.max_tokens,
                )
                verification: dict[str, Any] = {"applied": None, "resolved": None}
                if task.get("repo_path") and task.get("verify_cmd"):
                    patch = extract_unified_diff(llm_out["text"])
                    verification = verify_patch_in_git_worktree(task["repo_path"], patch, task["verify_cmd"])

                row = {
                    "task_id": tid,
                    "stratum": task.get("stratum", "high_relevance_fresh"),
                    "arm": arm,
                    "gate_status": dec.status,
                    "record_id": dec.record_id,
                    "drifted_files": list(dec.drifted_files),
                    "hydrated_tokens": dec.estimated_tokens,
                    "gating_llm_calls": dec.gating_llm_calls,
                    "prompt_tokens": llm_out["prompt_tokens"],
                    "completion_tokens": llm_out["completion_tokens"],
                    "finish_reason": llm_out["finish_reason"],
                    "latency_s": llm_out["latency_s"],
                    "applied": verification["applied"],
                    "resolved": verification["resolved"],
                }
                append_checkpoint(args.checkpoint, row)
                runs.append(row)
        report["runs"] = runs

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {args.suite} report ({report['mode']}) to {args.output}")


if __name__ == "__main__":
    main()
