#!/usr/bin/env python3
"""ARIS Statistical Analysis & LaTeX Table Generator for TraceGate M2/M3 Results.

Computes:
  - Per-arm Resolved (%), Wilson 95% CI, Rescue Rate, Harm Rate, Net Gain (Rescue - Harm),
    Reuse Coverage, Mean Steps, Mean Reads, Mean Prompt Tokens, Truncation Count, and Gating LLM Calls.
  - Paired Bootstrap 95% CIs (10,000 resamples) and Exact Two-Sided McNemar p-values
    against `cell_0_stateless` and `cell_1_1_rag_prose`.
  - Stratified breakdown across `high_relevance_fresh`, `high_relevance_drifted`, and `distractor`.
  - Ready-to-include LaTeX table (`table_m2_main.tex`) and Coverage-Harm Pareto Frontier plot
    (`fig_pareto_frontier.png`) when matplotlib is available.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
from collections import defaultdict
from pathlib import Path
from typing import Any


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return (round(max(0.0, center - half), 4), round(min(1.0, center + half), 4))


def exact_mcnemar_p(b: int, c: int) -> float:
    """Exact two-sided binomial McNemar p-value for discordant counts (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    m = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, m + 1)) / (2**n)
    return round(min(1.0, 2.0 * tail), 6)


_SEED_SUFFIX_RE = re.compile(r"^(.*)__seed(\d+)$")


def _split_task_seed(row: dict[str, Any]) -> tuple[str, int]:
    tid = str(row["task_id"])
    if "base_task_id" in row and "seed" in row:
        return str(row["base_task_id"]), int(row["seed"])
    m = _SEED_SUFFIX_RE.match(tid)
    if m:
        return m.group(1), int(m.group(2))
    return tid, int(row.get("seed", 1))


def paired_bootstrap_diff_ci(
    a_vals: list[float] | list[int],
    b_vals: list[float] | list[int],
    n_resamples: int = 10000,
    seed: int = 42,
) -> tuple[float, float, float]:
    """Paired bootstrap 95% CI for mean(a_vals) - mean(b_vals)."""
    assert len(a_vals) == len(b_vals)
    n = len(a_vals)
    if n == 0:
        return (0.0, 0.0, 0.0)
    rng = random.Random(seed)
    diffs = [float(a) - float(b) for a, b in zip(a_vals, b_vals)]
    obs = sum(diffs) / n
    samples: list[float] = []
    for _ in range(n_resamples):
        total = 0.0
        for _j in range(n):
            total += diffs[rng.randrange(n)]
        samples.append(total / n)
    samples.sort()
    lo = samples[int(0.025 * n_resamples)]
    hi = samples[int(0.975 * n_resamples)]
    return (round(obs, 4), round(lo, 4), round(hi, 4))


def _analyze_subset(runs: list[dict[str, Any]], baseline_arm: str = "cell_0_stateless") -> dict[str, Any]:
    by_arm: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for row in runs:
        by_arm[row["arm"]][row["task_id"]] = row

    if baseline_arm not in by_arm and by_arm:
        # Fallback baseline for M3 suites without cell_0_stateless
        for cand in ("m3_drift_binary_delete", "m3_timing_ambient", "cell_2_2_tracegate"):
            if cand in by_arm:
                baseline_arm = cand
                break
        else:
            baseline_arm = sorted(by_arm.keys())[0]

    base_map = by_arm.get(baseline_arm, {})
    arm_metrics: dict[str, Any] = {}
    paired_tests: dict[str, Any] = {}

    for arm, task_map in sorted(by_arm.items()):
        rows = list(task_map.values())
        n = len(rows)
        resolved = sum(1 for r in rows if r.get("resolved") is True)
        applied = sum(1 for r in rows if r.get("applied") is True)
        triggered = sum(1 for r in rows if r.get("gate_status") != "ABSTAIN")
        truncated = sum(1 for r in rows if r.get("finish_reason") == "length")
        mean_prompt_toks = round(sum(r.get("prompt_tokens", 0) for r in rows) / n, 1) if n else 0.0
        mean_comp_toks = round(sum(r.get("completion_tokens", 0) for r in rows) / n, 1) if n else 0.0
        mean_steps = round(sum(r.get("steps", 1) for r in rows) / n, 2) if n else 0.0
        mean_reads = round(sum(r.get("reads", 0) for r in rows) / n, 2) if n else 0.0
        mean_latency = round(sum(r.get("latency_s", 0.0) for r in rows) / n, 2) if n else 0.0
        gating_calls = sum(int(r.get("gating_llm_calls", 0)) for r in rows)

        rescue = 0
        harm = 0
        paired_n = 0
        a_vec: list[int] = []
        b_vec: list[int] = []
        for tid, r in sorted(task_map.items()):
            if tid in base_map and r.get("resolved") is not None and base_map[tid].get("resolved") is not None:
                a_ok = int(bool(r["resolved"]))
                b_ok = int(bool(base_map[tid]["resolved"]))
                a_vec.append(a_ok)
                b_vec.append(b_ok)
                paired_n += 1
                if a_ok == 1 and b_ok == 0:
                    rescue += 1
                elif a_ok == 0 and b_ok == 1:
                    harm += 1

        rescue_rate = round(rescue / paired_n, 4) if paired_n else 0.0
        harm_rate = round(harm / paired_n, 4) if paired_n else 0.0

        # Multi-seed aggregation (prevents pseudo-replication when --repeat > 1)
        by_seed: dict[int, list[dict[str, Any]]] = defaultdict(list)
        by_base: dict[str, list[int]] = defaultdict(list)
        for r in rows:
            btid, s_idx = _split_task_seed(r)
            by_seed[s_idx].append(r)
            if r.get("resolved") is not None:
                by_base[btid].append(int(bool(r["resolved"])))
        n_seeds = len(by_seed)
        n_unique_tasks = len(by_base)
        seed_rates = {
            str(s): round(sum(1 for r in s_rows if r.get("resolved") is True) / len(s_rows), 4)
            for s, s_rows in sorted(by_seed.items())
            if s_rows
        }
        std_resolve: float | None = None
        if n_seeds > 1:
            rate_vals = list(seed_rates.values())
            mean_r = sum(rate_vals) / len(rate_vals)
            std_resolve = round(
                math.sqrt(sum((x - mean_r) ** 2 for x in rate_vals) / (len(rate_vals) - 1)),
                4,
            )

        arm_metrics[arm] = {
            "n": n,
            "n_unique_tasks": n_unique_tasks,
            "n_seeds": n_seeds,
            "resolved": resolved,
            "applied": applied,
            "resolve_rate": round(resolved / n, 4) if n else 0.0,
            "wilson_95_ci": list(wilson_ci(resolved, n)),
            "reuse_coverage": round(triggered / n, 4) if n else 0.0,
            "rescue_count": rescue,
            "harm_count": harm,
            "rescue_rate": rescue_rate,
            "harm_rate": harm_rate,
            "net_gain": round(rescue_rate - harm_rate, 4),
            "mean_steps": mean_steps,
            "mean_reads": mean_reads,
            "mean_prompt_tokens": mean_prompt_toks,
            "mean_completion_tokens": mean_comp_toks,
            "mean_latency_s": mean_latency,
            "gating_llm_calls": gating_calls,
            "truncated_runs": truncated,
        }
        if n_seeds > 1:
            arm_metrics[arm]["seed_resolve_rates"] = seed_rates
            arm_metrics[arm]["std_resolve_rate"] = std_resolve

        if arm != baseline_arm and paired_n > 0:
            if n_seeds > 1:
                # Task-level paired bootstrap over independent base_task_ids (no pseudo-replication)
                base_by_seed: dict[int, dict[str, int]] = defaultdict(dict)
                arm_by_seed: dict[int, dict[str, int]] = defaultdict(dict)
                base_by_task: dict[str, list[int]] = defaultdict(list)
                arm_by_task: dict[str, list[int]] = defaultdict(list)
                for tid, r in sorted(task_map.items()):
                    if tid in base_map and r.get("resolved") is not None and base_map[tid].get("resolved") is not None:
                        btid, s_idx = _split_task_seed(r)
                        a_ok = int(bool(r["resolved"]))
                        b_ok = int(bool(base_map[tid]["resolved"]))
                        arm_by_seed[s_idx][btid] = a_ok
                        base_by_seed[s_idx][btid] = b_ok
                        arm_by_task[btid].append(a_ok)
                        base_by_task[btid].append(b_ok)
                shared_base = sorted(set(arm_by_task.keys()) & set(base_by_task.keys()))
                a_task_means = [sum(arm_by_task[b]) / len(arm_by_task[b]) for b in shared_base]
                b_task_means = [sum(base_by_task[b]) / len(base_by_task[b]) for b in shared_base]
                t_diff, t_lo, t_hi = paired_bootstrap_diff_ci(a_task_means, b_task_means)
                per_seed_p: dict[str, float] = {}
                for s_idx in sorted(arm_by_seed.keys()):
                    sb = sum(1 for btid, v in arm_by_seed[s_idx].items() if v == 1 and base_by_seed[s_idx].get(btid) == 0)
                    sc = sum(1 for btid, v in arm_by_seed[s_idx].items() if v == 0 and base_by_seed[s_idx].get(btid) == 1)
                    per_seed_p[str(s_idx)] = exact_mcnemar_p(sb, sc)
                paired_tests[f"{arm}_vs_{baseline_arm}"] = {
                    "paired_n": paired_n,
                    "paired_n_unique_tasks": len(shared_base),
                    "n_seeds": n_seeds,
                    "arm_only": rescue,
                    "baseline_only": harm,
                    "per_seed_mcnemar_p": per_seed_p,
                    "task_level_bootstrap_diff_95_ci": [t_diff, t_lo, t_hi],
                    "exploratory_pooled_mcnemar_p": exact_mcnemar_p(rescue, harm),
                }
            else:
                diff, lo, hi = paired_bootstrap_diff_ci(a_vec, b_vec)
                paired_tests[f"{arm}_vs_{baseline_arm}"] = {
                    "paired_n": paired_n,
                    "arm_only": rescue,
                    "baseline_only": harm,
                    "exact_mcnemar_p": exact_mcnemar_p(rescue, harm),
                    "bootstrap_diff_95_ci": [diff, lo, hi],
                }

    # Additional head-to-head comparison vs cell_1_1_rag_prose when present
    if "cell_1_1_rag_prose" in by_arm and baseline_arm != "cell_1_1_rag_prose":
        rag_map = by_arm["cell_1_1_rag_prose"]
        for arm in ("cell_2_2_tracegate", "cell_2_1_pred_prose", "cell_1_2_rag_span"):
            if arm not in by_arm:
                continue
            a_vec, b_vec = [], []
            a_only = b_only = 0
            for tid, r in sorted(by_arm[arm].items()):
                if tid in rag_map and r.get("resolved") is not None and rag_map[tid].get("resolved") is not None:
                    a_ok = int(bool(r["resolved"]))
                    b_ok = int(bool(rag_map[tid]["resolved"]))
                    a_vec.append(a_ok)
                    b_vec.append(b_ok)
                    if a_ok == 1 and b_ok == 0:
                        a_only += 1
                    elif a_ok == 0 and b_ok == 1:
                        b_only += 1
            if a_vec:
                diff, lo, hi = paired_bootstrap_diff_ci(a_vec, b_vec)
                paired_tests[f"{arm}_vs_cell_1_1_rag_prose"] = {
                    "paired_n": len(a_vec),
                    "arm_only": a_only,
                    "baseline_only": b_only,
                    "exact_mcnemar_p": exact_mcnemar_p(a_only, b_only),
                    "bootstrap_diff_95_ci": [diff, lo, hi],
                }

    return {"baseline_arm": baseline_arm, "arms": arm_metrics, "paired_tests": paired_tests}


def analyze_runs(runs: list[dict[str, Any]], baseline_arm: str = "cell_0_stateless") -> dict[str, Any]:
    overall = _analyze_subset(runs, baseline_arm=baseline_arm)
    strata_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in runs:
        if "stratum" in row:
            strata_groups[str(row["stratum"])].append(row)
    if strata_groups:
        overall["by_stratum"] = {
            st: _analyze_subset(st_rows, baseline_arm=baseline_arm)
            for st, st_rows in sorted(strata_groups.items())
        }
    return overall


def render_latex_table(analysis: dict[str, Any]) -> str:
    lines = [
        r"\begin{table}[t]",
        r"\centering",
        r"\caption{Main De-Confounded $2\times 2$ Evaluation on Stratified Benchmark.}",
        r"\label{tab:m2_main}",
        r"\begin{tabular}{lccccccc}",
        r"\toprule",
        r"Arm & Resolved (\%) & Rescue (\%) & Harm (\%) & Net Gain & Coverage (\%) & Mean Steps & Mean Tokens \\",
        r"\midrule",
    ]
    for arm, m in analysis["arms"].items():
        arm_esc = arm.replace("_", r"\_")
        res_str = (
            f"{m['resolve_rate']*100:.1f} $\\pm$ {m['std_resolve_rate']*100:.1f}"
            if m.get("std_resolve_rate") is not None
            else f"{m['resolve_rate']*100:.1f}"
        )
        lines.append(
            f"{arm_esc} & {res_str} & {m['rescue_rate']*100:.1f} & "
            f"{m['harm_rate']*100:.1f} & {m['net_gain']*100:+.1f} & "
            f"{m['reuse_coverage']*100:.1f} & {m.get('mean_steps', 1.0):.2f} & {m['mean_prompt_tokens']:.0f} \\\\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    return "\n".join(lines) + "\n"


def plot_pareto_frontier(analysis: dict[str, Any], out_path: Path) -> bool:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return False

    arms = analysis["arms"]
    fig, ax = plt.subplots(figsize=(6.2, 4.2), dpi=180)
    for arm, m in arms.items():
        x = m["harm_rate"] * 100.0
        y = m["reuse_coverage"] * 100.0
        is_tg = "tracegate" in arm
        ax.scatter(x, y, s=90 if is_tg else 55, marker="*" if is_tg else "o", label=arm)
        ax.annotate(arm, (x, y), textcoords="offset points", xytext=(5, 4), fontsize=7.5)
    ax.set_xlabel("Harmful-Memory Regression Rate (%) ↓")
    ax.set_ylabel("Reuse Coverage (%) ↑")
    ax.set_title("TraceGate Coverage–Harm Pareto Frontier")
    ax.grid(True, linestyle="--", alpha=0.35)
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze TraceGate M2/M3 JSON results")
    parser.add_argument("--input", type=Path, required=True, help="Raw M2/M3 report JSON from run_m2_m3_m4_harness.py")
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-tex", type=Path, default=None)
    parser.add_argument("--output-fig", type=Path, default=None)
    args = parser.parse_args()

    raw = json.loads(args.input.read_text(encoding="utf-8"))
    runs = raw.get("runs", [])
    if not runs:
        raise SystemExit("ERROR: Input file contains no live `runs` (was it a --dry-run report?).")

    analysis = analyze_runs(runs)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(analysis, indent=2, ensure_ascii=False), encoding="utf-8")

    if args.output_tex:
        args.output_tex.parent.mkdir(parents=True, exist_ok=True)
        args.output_tex.write_text(render_latex_table(analysis), encoding="utf-8")
    if args.output_fig:
        plot_pareto_frontier(analysis, args.output_fig)

    print(json.dumps(analysis, indent=2))


if __name__ == "__main__":
    main()
