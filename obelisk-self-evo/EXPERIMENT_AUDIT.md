# Experiment & Claim Audit Report (Jetson M2/M3/M4 — Commit `5880f41`)

`[ARIS effort: max | assurance: submission | date: 2026-12-15]`
- **Review Provenance**: Fresh cold-context independent subagent (`review_independence: "same-family"`, `acceptance_status: "provisional"`).
- **Layer 1 (`/experiment-audit`) Verdict**: **`FAIL`** (confounded by DeepSeek truncation, single-seed variance, and single-repo Django skew; zero harness routing bugs confirmed by Gate 0 forensics).
- **Layer 2 (`/result-to-claim`) Verdict**: **`FAIL`** (`C1: CONTRADICTED`, `C2a: CONTRADICTED`, `C2b: UNSUPPORTED`, `C3: CONTRADICTED`).
- **`/novelty-check` Verdict**: **`NEEDS_REPOSITIONING`** (genuine narrow niche beyond MemTrace `arXiv:2610.04838`, but unsubstantiated until proven head-to-head against binary invalidation on an evolving multi-repo benchmark).

## 1. Layer 1 (`/experiment-audit`) Findings

### Sound / Verified
- Ground-truth evaluation uses real executable `test_patch` verification (`real_gt`), not synthetic proxies.
- Pre-flight gating invariants pass cleanly (`cell_2_2_tracegate`: `68/68` high-relevance trigger, `0/34` distractor trigger, `max_hydrated_tokens = 472 <= 600`, `gating_llm_calls = 0`).
- `qwen3.8-flash` completed all 612 M2 runs with `0` truncations.
- **Gate 0 Forensics (Passed — No Gating Bug)**: Direct inspection of `results/m3_drift_results.json` and `results/m2_main_deepseek.json` confirms `30/30` `PASS_FRESH` on `m3_drift_binary_delete` fresh controls and `34/34` `ABSTAIN` on `cell_2_2_tracegate` distractors. The `17/30` vs `11/30` (+20 pp) M3 fresh swing and `13/34` vs `10/34` (-8.8 pp) distractor swing are caused strictly by `deepseek-v4.1-flash` sampling stochasticity and `20.6%–30.4%` truncation (`5–10` truncated runs per 30–34 task slice).

### Blocking Defects
1. **Severe Truncation Confound on Sole Ablation Model (`deepseek-v4.1-flash`)**: `21–31/102` runs per arm truncate at `max_tokens=6144`. Because DeepSeek was the sole model for M3 and M4, M3 fresh controls swung by `±20 pp` and M4 ended with `75.0% (27/36)` stale and `60.0% (18/30)` valid episodes in `no_edit`.
2. **Distractor Stratum Polarity Reversal**: 100%-triggered distractor arms (`cell_1_1_rag_prose`, `cross_session_scroll`) outperformed `cell_0_stateless` by `+11.8 pp` to `+14.7 pp` on `qwen3.8-flash` (`23/34`, `24/34` vs `19/34`), indicating same-repo historical records act as helpful domain priming rather than harmful distractors.
3. **Repo Skew & Retired Benchmark**: The 128-task pool is **89.1% Django** (`114/128`), and SWE-bench Verified was retired by OpenAI in Feb 2026.
4. **Statistical Pooling Caveat**: Pooling Model A + Model B into `N=68` paired McNemar tests treats model-task pairs as independent observations without accounting for within-task correlation or multiple comparisons across 5 baselines.

## 2. Layer 2 (`/result-to-claim`) Verdicts (Frozen v1 Contract)

| Claim | Verdict | Primary Evidence |
| :--- | :--- | :--- |
| **C1** (Zero-LLM Structured Predicates) | **`CONTRADICTED`** | Pooled TG (`109/204 = 53.43%`) trails `cross_session_scroll` (`111/204 = 54.41%`, `p=0.8974`) and is non-significant vs stateless (`102/204 = 50.00%`, `p=0.4500`). On distractors, TG trails `cell_1_1` and `scroll` on both models. |
| **C2a** (Net-Recovery Span Slicing) | **`CONTRADICTED`** | `(2,2)` vs `(2,1)` increases steps on both models (`3.83` vs `3.71`; `3.55` vs `3.47`). `(1,2)` vs `(1,1)` loses overall accuracy on both models. |
| **C2b** (Drift-Induced Edit-Stripping) | **`UNSUPPORTED`** | M3 drifted is `9/30` vs `8/30` (`p=1.0`) under `N=30` (below contract `N=40–60`). M2 pooled drifted TG vs `cell_1_2_rag_span` (`p=0.0127`) conflates predicate gating with edit-stripping. |
| **C3** (Bounded-Mistake Local Revocation) | **`CONTRADICTED`** | v0.3 fails both bounds (`max_stale_inj=9`, `1/7` revoked, `FP=13.33%`). Counterfactual v0.4a fixes FP (`0.0%`) but retains `max_stale_inj=9` (`1/7` revoked) due to `75%` `no_edit` stalls; v0.4b cuts `max_stale_inj=4` (`6/7` revoked) but blows up FP to `53.3% (8/15)`. |

## 3. Required Closing Gates (Gate 1 -> Gate 3)
1. **Gate 0 (Done)**: Confirmed zero gating bug; root cause is DeepSeek truncation/stochasticity. Implemented `v0.4a` episode-level settlement (`tracegate/store.py`) and `--stratum` / `--repeat` multi-seed CLI (`scripts/run_m2_m3_m4_harness.py`), verified by 13/13 passing unit tests.
2. **Gate 1 (`M3-v2`, Decisive Kill-Gate)**: Run `{stateless, binary_invalidation, edit_stripping}` on `qwen3.8-flash` (0% truncation, `temperature=0`, `agent_steps=6`) over **SWE-EVO (46 evolving Python tasks)** or 3-seed `high_relevance_drifted` (`N=102`). Pass bar: `edit_stripping > binary_invalidation` (`p < 0.05`).
3. **Gate 2 (`M4-v2`)**: Run episode-level revocation (and memory-grounded failure attribution) on non-truncating `qwen3.8-flash` (`agent_steps=6`). Pass bar: `max_stale_injections <= 2–3` AND `FP_valid <= 10%`.
4. **Gate 3 (`M2-v2`, Only After Gates 1–2 Pass)**: 4-arm (`stateless`, `cross_session_scroll`, `binary_invalidation`, `tracegate_v2`) × SWE-EVO (46 tasks) × 2 non-truncating models (`368` runs total), reporting per-model exact McNemar p-values and paired Harm/Gain rates.
