# TraceGate Experiment Log

> **Integrity Rule (ARIS)**: Never record estimated, simulated, or placeholder numbers as real benchmark results. Every figure below traces directly to saved raw JSON logs executed in the sandbox against real `unittest` and `git` repositories.

## M0 — Deterministic Core & Harness Verification (CPU-only, $0)

- **Date**: 2026-12-13 (v0.3 core) / 2026-12-14 (M2/M3/M4 harness + analyzer)
- **Command**: `python3 -m unittest discover -s tests -v`
- **Result**: **Ran 10 tests in 0.171s — OK** (6 core M0 tests covering v0.2 sibling-file non-collision and v0.3 error-class-shifting revocation + 4 M2/M3/M4 harness tests covering 6-arm 2×2 routing & token parity, 4 drift policies, M4 longitudinal revocation CLI dry-run, and statistical analyzer math/LaTeX).

## M1 — Controlled Executable Repo Benchmark (`deepseek-v4.1-flash`, `N = 24`, 96 runs/iteration)

| Iteration | Protocol / Fix | `B0_stateless` | `B1_rag_blind` | `A1_TG_NoDrift` | `TraceGate_full` | Key Audit / Scientific Finding |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **M1-v1** | Initial (`max_tokens=1200`, isolated store) | 15/24 (62.5%) | 20/24 (83.3%, 2 harms) | 20/24 (83.3%, 1 harm) | 21/24 (87.5%, 0 harms, $p=0.0312$ vs B0) | Layer-1 Audit (`WARN`) caught `max_tokens=1200` reasoning truncation + pool asymmetry. |
| **M1-v2** | De-confounded (`max_tokens=4096`, shared 24-record store), v0.1 | 20/24 (83.3%) | 23/24 (95.8%, 1 harm) | 20/24 (83.3%, 2 harms) | 21/24 (87.5%, 1 harm) | Exposed v0.1 directory-scope sibling-file collision bug (4/8 distractor FPs, 2/8 fresh collisions). |
| **M1-v3** | **TraceGate v0.2** (witness-file anchoring), shared store, `max_tokens=4096` | **19/24 (79.2%)** | **23/24 (95.8%, 0 harms)** | **24/24 (100.0%)** | **24/24 (100.0%, 0 harms)** | Gate routing 24/24 (0% distractor FP, 0 wasted tokens). Fresh: 8/8 vs B0 4/8; overall vs B0: McNemar 5–0 ($p=0.0625$). |

## M1.5 — Multi-File Drifted Tool-Use Loop (C2) & Live Sequential Revocation (C3) (`deepseek-v4.1-flash`)

### M1.5-A: Multi-File Drifted Repos (`N = 8`, 3-step tool budget: `READ` / `PATCH`)
- `B0_binary_delete`: **8/8 (100%)** | mean steps: **2.75** | mean reads: **1.62** | mean prompt tokens: **1153.1**
- `B1_blind_replay`: **8/8 (100%)** | mean steps: **2.62** | mean reads: **1.50** | mean prompt tokens: **1497.6**
- `TraceGate_drifted`: **7/8 (87.5%)** | mean steps: **2.62** | mean reads: **1.38** (lowest reads) | mean prompt tokens: **1479.4**
- **Honest Finding (Layer 2 Audit: `CONTRADICTED` on C2b)**: `TraceGate_drifted` reduced mean file reads (`1.38` vs `1.62`), but dropped to 7/8 (`87.5%`) while spending `+326.3` more prompt tokens than `B0_binary_delete`. Harder non-ceiling multi-file repos in M3 are required to test whether C2b holds or must be downgraded/cut.

### M1.5-B: Live Multi-Episode Sequential Revocation (`4` poisoned spans × `4` sequential episodes)
- **Before v0.3 Fix** (exact `error_class` persistence check):
  - `NoRevoke_k_inf`: `mean = 4.0` injections/span, `revoked = 0/4`
  - `TraceGate_k2` (v0.2): `mean = 2.5`, `revoked = 3/4` — **caught real failure mode** on `c2_01_auth_policy`: poisoned patch masked `KeyError` into `AssertionError`, bypassing exact-class persistence!
- **After v0.3 Fix** (`store.py`: any non-zero post-edit failure of `cmd_family` disconfirms):
  - `NoRevoke_k_inf`: `mean = 4.0`, `max = 4`, `revoked = 0/4`
  - `TraceGate_k2` (v0.3): **`mean = 2.0`, `max = 2`, `revoked = 4/4`** (strictly bounded at `<= 2` failures per stale span; false-positive eviction rate on valid spans pending M4).

## M2 / M3 / M4 — Live SWE-bench Verified Stratified Evaluation on Jetson Orin (Completed 2026-12-14)

- **Execution Substrate**: Jetson AGX Orin (ARM64, 61 GB RAM, `/ssd/auto-research/obelisk-self-evo`, Python 3.10 `.venv`), isolated `git worktree` checkouts at exact `base_commit` with ground-truth `test_patch` verification and 4-step `READ`/`GREP`/`EDIT` loop (`max_tokens=6144`).
- **Task Pool Verification (`scripts/build_swebench_eval.py`)**: 269 candidate pure-Python SWE-bench Verified tasks evaluated via gold `FAIL -> PASS` reproduction -> **128 verified executable tasks** (`django/django` 114, `pylint-dev/pylint` 9, `pytest-dev/pytest` 3, `psf/requests` 2). All seeded `TraceGateRecord`s originate strictly from prior real git commits before `base_commit` (zero gold-patch leakage).
- **Pre-Flight Diagnostic (`results/m2_dry_diagnostics.json`, `N = 102`: 34 fresh + 34 drifted + 34 distractor)**:
  - `cell_2_2_tracegate`: High-Relevance Trigger `68/68 (100%)` (`34` fresh, `34` live git-drifted), Distractor Trigger `0/34 (0%)`, `max_hydrated_tokens = 472 <= 600`, `gating_llm_calls = 0`.
  - `cell_1_1_rag_prose`: Distractor Trigger `34/34 (100%)`, `max_hydrated_tokens = 201 <= 600`.

### M2 Main 2×2 Results (`N = 102` × 6 arms = 612 runs/model; 2 Model Families)

| Model | Arm | Overall (`N=102`) | Fresh (`N=34`) | **Drifted (`N=34`)** | Distractor (`N=34`) | Rescue / Harm | Net Gain | Mean Steps | Mean Prompt Tok | Truncated |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `deepseek-v4.1-flash` | `cell_0_stateless` | 40/102 (39.2%) | 50.0% | 29.4% | 38.2% | 0 / 0 | +0.0% | 3.75 | 11,479.7 | 27 |
| `deepseek-v4.1-flash` | `cell_1_1_rag_prose` | 39/102 (38.2%) | 44.1% | 29.4% | 41.2% | 11 / 12 | -1.0% | 3.69 | 10,753.1 | 29 |
| `deepseek-v4.1-flash` | `cell_1_2_rag_span` | 38/102 (37.3%) | 50.0% | 26.5% | 35.3% | 13 / 15 | -2.0% | 3.67 | 12,098.3 | 28 |
| `deepseek-v4.1-flash` | `cell_2_1_pred_prose` | 37/102 (36.3%) | 41.2% | 32.4% | 35.3% | 13 / 16 | -2.9% | 3.71 | 10,071.5 | 21 |
| `deepseek-v4.1-flash` | **`cell_2_2_tracegate`** | **42/102 (41.2%)** | **55.9%** | **38.2% (#1)** | 29.4% | **19 / 17** | **+2.0%** | 3.83 | 12,827.3 | 30 |
| `deepseek-v4.1-flash` | `cross_session_scroll` | 43/102 (42.2%) | 55.9% | 29.4% | 41.2% | 15 / 12 | +2.9% | 3.68 | 12,443.6 | 31 |
| `qwen3.8-flash` | `cell_0_stateless` | 62/102 (60.8%) | 73.5% | 52.9% | 55.9% | 0 / 0 | +0.0% | 3.71 | 9,388.8 | 0 |
| `qwen3.8-flash` | `cell_1_1_rag_prose` | 69/102 (67.6%) | 76.5% | 58.8% | 67.6% | 18 / 11 | +6.9% | 3.60 | 9,493.7 | 0 |
| `qwen3.8-flash` | `cell_1_2_rag_span` | 66/102 (64.7%) | 79.4% | 50.0% | 64.7% | 17 / 13 | +3.9% | 3.55 | 11,950.8 | 0 |
| `qwen3.8-flash` | `cell_2_1_pred_prose` | 62/102 (60.8%) | 70.6% | 55.9% | 55.9% | 16 / 16 | +0.0% | 3.47 | 8,755.3 | 0 |
| `qwen3.8-flash` | **`cell_2_2_tracegate`** | **67/102 (65.7%)** | 67.6% | **70.6% (#1)** | 58.8% | 16 / 11 | **+4.9%** | 3.55 | 10,741.5 | 0 |
| `qwen3.8-flash` | `cross_session_scroll` | 68/102 (66.7%) | 67.6% | 61.8% | 70.6% | 17 / 11 | +5.9% | 3.44 | 11,076.9 | 0 |

- **Raw Logs & Artifacts**: `results/m2_main_deepseek.json`, `results/m2_statistical_analysis_deepseek.json`, `results/table_m2_main_deepseek.tex`, `results/fig_pareto_frontier_deepseek.png`, `results/m2_main_qwen.json`, `results/m2_statistical_analysis_qwen.json`, `results/table_m2_main_qwen.tex`, `results/fig_pareto_frontier_qwen.png`.
- **Key Scientific Findings**:
  - **Strongest signal on `high_relevance_drifted` across both model families**: `cell_2_2_tracegate` ranked **#1 of all 6 arms** on both `deepseek-v4.1-flash` (`38.2%` vs `26.5%` for ungated `cell_1_2_rag_span` and `29.4%` for `cell_0_stateless`) and `qwen3.8-flash` (`70.6%` vs `50.0%` for `cell_1_2_rag_span` and `52.9%` for `cell_0_stateless`). Pooled across both backbones on `high_relevance_drifted` (`N = 68` paired model-task runs), `cell_2_2_tracegate` significantly outperforms ungated span injection `cell_1_2_rag_span` (exact two-sided McNemar **14 vs 3**, **$p = 0.0127$**).
  - **Honest limitations**: Overall mixed-stratum differences (`N = 102`) are not significant at $p < 0.05$; same-repo sibling records on `distractor` tasks acted as mild style hints for `qwen3.8-flash` rather than poisoning it; no clear step reduction was observed over prose summaries (`C2a` unconfirmed under 4-step cap).

### M3 1D Ablations (`N = 60`: 30 Fresh + 30 Drifted, `deepseek-v4.1-flash`)

1. **Drift Policy (`results/m3_drift_analysis.json`, 240 runs)**:
   - `m3_drift_edit_stripping` (TraceGate): **26/60 (43.3%)** overall | **9/30 (30.0%)** drifted | **0** gating LLM calls (mean prompt tokens: `13,987.6` overall, `16,445.8` drifted).
   - `m3_drift_llm_judge`: **24/60 (40.0%)** overall | **8/30 (26.7%)** drifted | **30** gating LLM calls (`10,767.0` tokens).
   - `m3_drift_no_check`: **21/60 (35.0%)** overall | **7/30 (23.3%)** drifted | **0** gating LLM calls (`15,809.7` tokens; `4.00` mean steps on drifted).
   - `m3_drift_binary_delete`: **19/60 (31.7%)** overall | **8/30 (26.7%)** drifted | **0** gating LLM calls (`11,215.7` tokens).
   - Paired McNemar `edit_stripping` vs `binary_delete`: `12 vs 5` ($p = 0.1435$, bootstrap 95% CI `[-1.7%, +25.0%]`); `edit_stripping` beats all 3 alternatives on resolve rate at zero gating LLM cost, at the cost of higher inspection-read prompt tokens on drifted tasks (`7.60` vs `6.43` mean reads).
2. **Trigger Timing (`results/m3_timing_analysis.json`, 120 runs)**:
   - `cell_2_2_tracegate` (Lazy): **23/60 (38.3%)** (`30.0%` drifted, `46.7%` fresh, `3.67` steps, `11,995.7` tokens) vs `m3_timing_ambient` (Session-Start): **17/60 (28.3%)** (`16.7%` drifted, `40.0%` fresh, `3.78` steps, `13,427.2` tokens) — Lazy wins by **+10.0pp** (`10 vs 4`, $p = 0.1796$; drifted stratum `+13.3pp`, `5 vs 1`).
3. **FTS5 Fallback (`results/m3_fallback_analysis.json`, 120 runs)**:
   - Strict `cell_2_2_tracegate`: **24/60 (40.0%)** vs `m3_fallback_fts5`: **23/60 (38.3%)** (`11 vs 10`, $p = 1.0$).

### M4 Live Longitudinal Revocation (`results/m4_longitudinal_results.json`, `N = 66` sequential episodes, `deepseek-v4.1-flash`)

- **Stream**: `36` stale-span episodes (across `12` silent-semantic-drift records) + `30` valid-span episodes (across `15` fresh records).
- **Conditioned $k=2$ Bound Verified**: Across all stale records, post-edit disconfirming episodes were strictly bounded at **$\le 2$** (`tg_m4_stale_01` revoked immediately after 2nd post-edit failure; `tg_m4_stale_06` had 1).
- **Measured Real-World Boundaries**:
  - Only `9/36` stale episodes reached a cleanly applied `EDIT` (the other `27/36` exhausted the 4-step budget in `READ`/`GREP` exploration without triggering `record_cmd_rerun`), yielding `max_stale_injections_per_record = 9`. This empirically confirms that C3's $k=2$ bound holds **strictly conditioned on episodes with an applied edit and post-edit test re-run**, not unconditionally over read-only stall loops.
  - **False-Positive Eviction Rate**: `2/15` valid records (**13.33%**, `tg_m4_valid_03` and `tg_m4_valid_09`) were evicted under the v0.3 any-failure rule after consecutive first-edit failures.
