# Research Acceptance Contract (ARIS W3 Phase 1.5)

`[ARIS effort: max | assurance: submission | status: GATED_ON_M2_M3_M4]`

This contract freezes which claims may enter `/paper-write` and defines explicit downgrade/cut rules so no unsupported or contradicted claim is ever defended rhetorically.

## 1. Frozen Claim Status

| Claim | Current Status (M1-v3 / M1.5) | Promotion Condition for `/paper-write` | Mandatory Fallback if Unmet |
| :--- | :--- | :--- | :--- |
| **C1** (Zero-LLM Structured Predicates) | `UNSUPPORTED` | M2 (`N >= 100`, $\ge 2$ model families) shows statistically significant reduction in `Harm Rate` vs `Cell (1,1)` & `Cross-Session Scroll` with positive `Net Gain`. | Narrow C1 to precision/cost advantage only; do not claim resolve-rate superiority without $p < 0.05$. |
| **C2a** (Net-Recovery Span Slicing) | `UNSUPPORTED` | M2 row-wise comparisons `(1,2) vs (1,1)` and `(2,2) vs (2,1)` demonstrate step savings at matched $\le 600$-token budget. | Report exact neutral trade-off or drop step-saving claim. |
| **C2b** (Drift-Induced Edit-Stripping) | `CONTRADICTED` | M3 (`N >= 40–60` non-saturated drifted tasks) shows `m3_drift_edit_stripping` beats `m3_drift_binary_delete` on `Resolved (%)` or net step/token cost. | **Downgrade or cut C2b**; report binary deletion as competitive/stronger if edit-stripping fails to clear the bar. |
| **C3** (Bounded-Mistake Local Revocation) | `PARTIALLY_SUPPORTED` | (1) Update prose to v0.3 rule (*any non-zero exit of `cmd_family` on first post-edit re-run*) with exact bound conditions; (2) M4 (`N >= 30` stale + `N >= 30` valid spans) confirms `max <= 2` on stale spans and low `False-Positive Eviction Rate` on valid spans. | Keep C3 strictly as a bounded-mistake systems heuristic with explicitly reported FP eviction trade-off. |

## 2. Hard Invariants Before Drafting LaTeX
- Zero fabricated or extrapolated M2/M3/M4 numbers; all pending slots remain `<!-- DATA_NEEDED: ... -->`.
- Every `truncated_runs` count must be attributed per arm in the raw analysis JSON.
- All external 2026 arXiv references must pass Layer 4 `/citation-audit` before entering `references.bib`.
