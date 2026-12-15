# Local Jetson Runbook v2 (TraceGate Stable Route — Closing Experiments)

`[ARIS effort: max | assurance: submission | date: 2026-12-15]`

This runbook executes the **minimal, high-leverage Jetson validation runs** needed to lock the TraceGate v2 claims (Cross-Session Code-Drift Graceful Degradation + Episode-Level Self-Revocation) with zero-truncation multi-seed statistical power.

## Prerequisites

* Pull latest `obelisk-self-evo/` updates (`tracegate/store.py` v0.4 `record_episode_outcome`, `scripts/run_m2_m3_m4_harness.py` `--stratum`, `--repeat`, `--revocation-mode`).

* Verify unit tests pass locally first:

```
cd obelisk-self-evo
python3 -m unittest discover -s tests -v
# Expected: Ran 13 tests ... OK

```

## Run 1 (Highest Priority, \~25–40 min): Qwen 3-Seed `high_relevance_drifted` Validation

Uses `qwen3.8-flash` (0% truncation rate in M2) with `--stratum high_relevance_drifted --repeat 3` (`34 x 3 = 102` paired task-seed runs) to eliminate single-seed variance and prove `edit_stripping` beats stateless, ungated span, and MemTrace-style `binary_delete`.

```
# 1a. M2 arms on high_relevance_drifted x 3 seeds
python3 scripts/run_m2_m3_m4_harness.py \
  --suite m2 \
  --tasks data/swebench_m2_102.jsonl \
  --store-db data/tracegate_m2.sqlite \
  --stratum high_relevance_drifted \
  --repeat 3 \
  --backend openai \
  --model qwen3.8-flash \
  --max-tokens 6144 \
  --agent-steps 6 \
  --workers 4 \
  --checkpoint results/ckpt_v2_drifted_qwen_3seed.jsonl \
  --output results/m2_v2_drifted_qwen_3seed.json

# 1b. M3 drift policies (edit_stripping vs binary_delete vs llm_judge vs no_check) on Qwen x 3 seeds
python3 scripts/run_m2_m3_m4_harness.py \
  --suite m3_drift \
  --tasks data/swebench_m2_102.jsonl \
  --store-db data/tracegate_m2.sqlite \
  --stratum high_relevance_drifted \
  --repeat 3 \
  --backend openai \
  --model qwen3.8-flash \
  --max-tokens 6144 \
  --agent-steps 6 \
  --workers 4 \
  --checkpoint results/ckpt_v2_m3_drift_qwen_3seed.jsonl \
  --output results/m3_v2_drift_qwen_3seed.json

```

## Run 2 (Fast, \~10–15 min): M4-v2 Live Episode-Level Self-Revocation (`episode_end`)

Re-runs the 66-episode M4 longitudinal stream with the v0.4 `episode_end` rule (`had_edit AND NOT resolved`) on zero-truncation `qwen3.8-flash` (`--agent-steps 6` so agents actually reach `EDIT` instead of stalling in `READ`/`GREP`).

```
cp data/tracegate_m4_seed.sqlite data/tracegate_m4_v2_qwen.sqlite
python3 scripts/run_m2_m3_m4_harness.py \
  --suite m4_longitudinal \
  --tasks data/swebench_m4_66.jsonl \
  --store-db data/tracegate_m4_v2_qwen.sqlite \
  --revocation-mode episode_end \
  --backend openai \
  --model qwen3.8-flash \
  --max-tokens 6144 \
  --agent-steps 6 \
  --output results/m4_v2_longitudinal_qwen.json

```

## Run 3 (Analyze & Generate Paper Tables)

```
python3 scripts/analyze_m2_results.py \
  --input results/m2_v2_drifted_qwen_3seed.json \
  --output-json results/m2_v2_drifted_qwen_3seed_analysis.json \
  --output-tex results/table_m2_v2_drifted_qwen_3seed.tex

python3 scripts/analyze_m2_results.py \
  --input results/m3_v2_drift_qwen_3seed.json \
  --output-json results/m3_v2_drift_qwen_3seed_analysis.json \
  --output-tex results/table_m3_v2_drift_qwen_3seed.tex

```

## Optional Run 4 (External Validity — SWE-EVO 46 Python Tasks)

If targeting ICSE / FSE / NeurIPS main track and preempting "SWE-bench Verified is retired" objections, convert SWE-EVO (`arXiv:2512.18470`, 46 pure-Python tasks across 7 repos) via `scripts/prepare_benchmark_jsonl.py` and run `cell_0_stateless`, `m3_drift_binary_delete`, and `cell_2_2_tracegate` on `qwen3.8-flash`.
