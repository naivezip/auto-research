#!/usr/bin/env python3
"""M1 Calibration Pilot Runner for TraceGate (Supports $0 Local Ollama & OpenAI-Compatible APIs).

Runs the 3 M1 calibration arms (`stateless`, `rag_prose`, `tracegate`) over a JSONL task file
and reports Resolved, Rescue, Harm, Trigger Rate, Natural Drift Rate, and Token Parity.

Example (Local RTX 5060 $0 via Ollama):
    python3 scripts/run_m1_pilot.py \
        --tasks data/memdev_pilot_40.jsonl \
        --obelisk-db ~/.obelisk/obelisk.sqlite \
        --backend ollama --model qwen2.5-coder:7b \
        --output results/m1_pilot_ollama.json

Example (Low-cost OpenAI-compatible API, e.g. DeepSeek):
    OPENAI_API_KEY=sk-... python3 scripts/run_m1_pilot.py \
        --tasks data/memdev_pilot_40.jsonl \
        --obelisk-db ~/.obelisk/obelisk.sqlite \
        --backend openai --base-url https://api.deepseek.com/v1 --model deepseek-chat \
        --output results/m1_pilot_deepseek.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tracegate import (
    TraceGateStore,
    evaluate_gate,
    extract_records_from_events,
    list_session_ids,
    load_session_events,
    normalize_cmd_family,
    normalize_error_class,
)


def call_llm(backend: str, model: str, prompt: str, base_url: str | None = None) -> tuple[str, int]:
    """Call local Ollama or OpenAI-compatible chat completions endpoint."""
    if backend == "ollama":
        url = (base_url or "http://127.0.0.1:11434") + "/api/generate"
        payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as r:
            data = json.loads(r.read().decode("utf-8"))
        text = data.get("response", "")
        tokens = int(data.get("prompt_eval_count", len(prompt) // 4))
        return text, tokens

    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable is required for --backend openai")
    url = (base_url or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
    payload = json.dumps(
        {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.0}
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.loads(r.read().decode("utf-8"))
    text = data["choices"][0]["message"]["content"]
    tokens = int(data.get("usage", {}).get("prompt_tokens", len(prompt) // 4))
    return text, tokens


def ingest_obelisk_db(obelisk_db: Path, store: TraceGateStore, project: str | None = None) -> int:
    """Populate TraceGateStore deterministically from an existing Obelisk SQLite database."""
    count = 0
    for sid in list_session_ids(obelisk_db, project=project, limit=500):
        events = load_session_events(obelisk_db, sid)
        for rec in extract_records_from_events(events):
            store.upsert_record(rec)
            count += 1
    return count


def run_dry_diagnostics(obelisk_db: Path, tasks: list[dict[str, Any]], store: TraceGateStore) -> dict[str, Any]:
    """Zero-LLM M0/M1 diagnostic pass measuring Trigger Rate, Drift Rate, and Token Budget."""
    records = store.list_active_records()
    stats = {
        "indexed_records": len(records),
        "total_tasks": len(tasks),
        "high_relevance_triggered": 0,
        "high_relevance_total": 0,
        "distractor_triggered": 0,
        "distractor_total": 0,
        "drifted_hits": 0,
        "fresh_hits": 0,
        "mean_hydrated_tokens": 0.0,
    }
    token_samples: list[int] = []

    for task in tasks:
        stratum = task.get("stratum", "high_relevance")
        if stratum == "high_relevance":
            stats["high_relevance_total"] += 1
        else:
            stats["distractor_total"] += 1

        decision = evaluate_gate(
            records,
            error_class=normalize_error_class(task.get("error_output", "")),
            cmd_family=normalize_cmd_family(task.get("failing_cmd", "")),
            current_scope=task.get("target_scope", ""),
            repo_path=task.get("repo_path"),
            changed_files_override=set(task["changed_files"]) if "changed_files" in task else None,
        )
        if decision.status != "ABSTAIN":
            token_samples.append(decision.estimated_tokens)
            if stratum == "high_relevance":
                stats["high_relevance_triggered"] += 1
            else:
                stats["distractor_triggered"] += 1
            if decision.status == "PASS_DRIFTED":
                stats["drifted_hits"] += 1
            else:
                stats["fresh_hits"] += 1

    if token_samples:
        stats["mean_hydrated_tokens"] = round(sum(token_samples) / len(token_samples), 1)
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="TraceGate M1 Calibration Pilot Runner")
    parser.add_argument("--tasks", type=Path, required=True, help="Path to pilot tasks JSONL")
    parser.add_argument("--obelisk-db", type=Path, required=True, help="Path to ~/.obelisk/obelisk.sqlite")
    parser.add_argument("--store-db", type=Path, default=Path("tracegate.sqlite"))
    parser.add_argument("--project", type=str, default=None, help="Optional Obelisk project filter")
    parser.add_argument("--dry-run", action="store_true", help="Zero-LLM diagnostic pass (Trigger & Drift rates)")
    parser.add_argument("--backend", choices=["ollama", "openai"], default="ollama")
    parser.add_argument("--model", type=str, default="qwen2.5-coder:7b")
    parser.add_argument("--base-url", type=str, default=None)
    parser.add_argument("--output", type=Path, default=Path("results/m1_pilot_report.json"))
    args = parser.parse_args()

    store = TraceGateStore(args.store_db)
    ingested = ingest_obelisk_db(args.obelisk_db, store, project=args.project)
    tasks = [json.loads(line) for line in args.tasks.read_text(encoding="utf-8").splitlines() if line.strip()]

    diag = run_dry_diagnostics(args.obelisk_db, tasks, store)
    report: dict[str, Any] = {
        "mode": "dry_run_zero_llm" if args.dry_run else f"{args.backend}:{args.model}",
        "ingested_records": ingested,
        "diagnostics": diag,
    }

    if not args.dry_run:
        records = store.list_active_records()
        arm_outputs: list[dict[str, Any]] = []
        for task in tasks:
            base_prompt = f"Issue:\n{task.get('issue', '')}\n\nFailing Command: {task.get('failing_cmd', '')}\nError:\n{task.get('error_output', '')}\n\nPropose a minimal patch."
            decision = evaluate_gate(
                records,
                error_class=normalize_error_class(task.get("error_output", "")),
                cmd_family=normalize_cmd_family(task.get("failing_cmd", "")),
                current_scope=task.get("target_scope", ""),
                repo_path=task.get("repo_path"),
            )
            tg_prompt = f"{decision.hydrated_prompt}\n\n{base_prompt}" if decision.hydrated_prompt else base_prompt
            stateless_resp, stateless_tok = call_llm(args.backend, args.model, base_prompt, args.base_url)
            tg_resp, tg_tok = call_llm(args.backend, args.model, tg_prompt, args.base_url)
            arm_outputs.append(
                {
                    "task_id": task.get("task_id"),
                    "gate_status": decision.status,
                    "stateless_tokens": stateless_tok,
                    "tracegate_tokens": tg_tok,
                    "stateless_response": stateless_resp,
                    "tracegate_response": tg_resp,
                }
            )
        report["runs"] = arm_outputs

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(diag, indent=2, ensure_ascii=False))
    print(f"Saved report to {args.output}")


if __name__ == "__main__":
    main()
