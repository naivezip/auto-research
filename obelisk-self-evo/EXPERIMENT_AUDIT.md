# ARIS Layer 1 & Layer 2 Audit Summary (`EXPERIMENT_AUDIT` + `RESULT_TO_CLAIM`)

> **Provenance**: `review_independence: "same-family"` | `acceptance_status: "provisional"` (independent cold-context Gemini subagents auditing raw claims and raw JSON logs with zero executor framing).

## 1. Layer 1 — Experiment Integrity Audit (`/experiment-audit`)
- **M1-v1 Initial Audit Verdict**: `WARN` (`TOKEN_TRUNCATION_CONFOUNDER_AND_UNDERPOWERED_ABLATIONS`)
  - **Remediation Completed in M1-v2 / M1-v3**:
    1. Raised `max_tokens` from `1200` to `4096` and logged `finish_reason`.
    2. Unified all 24 sessions into one shared `tracegate.sqlite` store; fixed TraceGate v0.1 directory-scope sibling-file collision bug in `tracegate/gate.py` (`v0.2` witness-file anchoring).
- **M1-v3 / M1.5 Follow-Up Layer 1 Status**: `BLOCKED` (for final submission sign-off)
  - `m1_v3_statistical_analysis.json` reports `"truncated_runs": 4` without per-arm attribution. Per-task JSONL logs and live M2/M3 harness logs must be audited before `/paper-write`.

## 2. Layer 2 — Result-to-Claim Audit (`/result-to-claim`) on M1-v3 + M1.5-A/B

- **Overall Submission Readiness Verdict**: **`FAIL`** (hold `/paper-write` until M2/M3/M4 live runs complete and pass re-audit).

| Claim | Classification | Exact Numeric Justification |
| :--- | :--- | :--- |
| **C1** (Zero-LLM Structured Predicates) | `UNSUPPORTED` | `TraceGate_full` `24/24` (100%) vs `B1_rag_blind` `23/24` (95.8%, McNemar `1 vs 0`, `p=1.0`) and vs `B0_stateless` `19/24` (79.2%, `5 vs 0`, `p=0.0625`). Severe ceiling effect (`B1` at 95.8%) and missing direct harm/coverage/latency metrics at scale. |
| **C2a** (Net-Recovery Span Slicing) | `UNSUPPORTED` | No prose-summary or un-sliced raw-trajectory baseline arm has been executed yet (implemented now in `tracegate/baselines.py` & `scripts/run_m2_m3_m4_harness.py`). |
| **C2b** (Drift-Induced Degradation) | `CONTRADICTED` | On M1.5-A (`n=8`), `TraceGate_drifted` scored `7/8` (87.5%) vs `B0_binary_delete` `8/8` (100%) and `B1_blind_replay` `8/8` (100%), while using `+326.3` more prompt tokens than `B0_binary_delete` (`1479.4` vs `1153.1`). |
| **C3** (Bounded-Mistake Revocation) | `PARTIALLY_SUPPORTED` | `v0.3` achieved `max=2`, `mean=2.0`, `4/4` revoked vs `NoRevoke_k_inf` (`mean=4.0`, `0/4` revoked), but only at `n=4` poisoned spans with **zero measurement of false-positive eviction on valid spans**. |

## 3. Claim-to-Implementation Discrepancies Flagged by Auditor
1. **C3 Trigger Semantics Mismatch (`v0.2` vs `v0.3`)**: `FINAL_PROPOSAL.md` §2.3 still states "identical `error_class = E`", whereas `tracegate/store.py` v0.3 broadened disconfirmation to *any* non-zero failure of `cmd_family` on the first post-edit re-run (to catch error-class-shifting regressions). The paper claim must be aligned to v0.3 and its false-positive eviction risk on valid spans must be measured in M4.
2. **C3 Bound Conditioning**: Avoid unconditional "guarantees $\le 2$ failures"; state the exact scope (bounded at $k=2$ episodes in which the agent edits and re-runs `cmd_family` with a non-zero exit).

## 4. Exact Blocking Requirements Before `/paper-write`
1. **M2 Main 2×2** (`N >= 100` non-saturated tasks, $\ge 2$ model families) via `scripts/run_m2_m3_m4_harness.py --suite m2` + `scripts/analyze_m2_results.py`.
2. **M3 1D Ablations** (`N >= 40–60` harder multi-file drifted tasks) testing `m3_drift`, `m3_timing`, `m3_fallback`. **Kill/Downgrade Rule for C2b**: if `TraceGate_drifted` still does not outperform `B0_binary_delete` on resolve rate or net step/token efficiency, downgrade or cut C2b honestly rather than defending it rhetorically.
3. **M4 Mixed Valid + Stale Stream** (`N >= 30` each) measuring both `max_injections_per_record` and `false_positive_evictions`.
4. **Layer 1 & Layer 4 Pre-Write Gates**: Re-run `/experiment-audit` on raw per-task JSONL logs and `/citation-audit` on all 2026 arXiv references before drafting LaTeX.
