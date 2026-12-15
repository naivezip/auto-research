# Research Acceptance Contract v2 (TraceGate Stable Route)

`[ARIS effort: max | assurance: submission | status: GATED_ON_GATE1_TO_GATE3]`

This v2 contract supersedes the v1 contract after the 2026-12-15 Layer 1 & Layer 2 audit of Jetson M2/M3/M4 results (`EXPERIMENT_AUDIT.md`, `AUDIT_VERDICTS.json`) and the 2026-12 novelty check against MemTrace (`arXiv:2610.04838`).

## 1. Retired v1 Claims (Explicitly Cut — Do Not Defend in Paper)
- **Retired C1 (Same-Repo Distractor Poisoning Prevention)**: `CONTRADICTED` — same-repo distractor injection boosted `qwen3.8-flash` above stateless (`67.65%`–`70.59%` vs `55.88%`).
- **Retired C2a (Step Savings over Prose Summaries)**: `CONTRADICTED` — `(2,2)` used more steps than `(2,1)` on both models (`3.83` vs `3.71`; `3.55` vs `3.47`).

## 2. Active v2 Claims & Strict Kill-Gates

| Claim (v2) | Current Audited Status | Promotion Condition for `/paper-write` | Mandatory Kill / Fallback Rule |
| :--- | :--- | :--- | :--- |
| **C1-v2** (Cross-Session Drift Graceful Degradation > Binary Invalidation) | `UNSUPPORTED` (M2 pooled drifted `p=0.0127` vs `rag_span`, but M3 drifted `9/30` vs `8/30` on truncating DeepSeek) | **Gate 1 (`M3-v2`)**: On zero-truncation `qwen3.8-flash` (`temperature=0`, `agent_steps=6`) over SWE-EVO (46 evolving tasks) or 3-seed `high_relevance_drifted` (`N=102`), `edit_stripping` beats MemTrace-style `binary_invalidation` (`p < 0.05`) or cuts step/token cost at matched resolution. | If `edit_stripping` ties `binary_invalidation` again under 0% truncation, **pivot paper to an empirical/diagnostic study** rather than a methods paper. |
| **C2-v2** (Episode-Level / Memory-Grounded Self-Revocation) | `CONTRADICTED` on v0.3 (`max=9`, `FP=13.3%`); v0.4a implemented (`0.0%` FP on replay, 13/13 tests OK) | **Gate 2 (`M4-v2`)**: Live run on zero-truncation `qwen3.8-flash` (`agent_steps=6`, `N>=30` stale + `N>=30` valid) achieves `max_stale_injections <= 3` AND `FP_valid <= 10%`. | Report exact precision/recall credit-assignment frontier (`v0.3` vs `v0.4a` vs `v0.4b`) as an empirical limitation/insight without claiming a universal `<=2` bound. |
| **C3-v2** (End-to-End Competitive Main Table on Evolving Benchmark) | `PENDING` (gated on Gates 1–2) | **Gate 3 (`M2-v2`)**: 4 arms (`stateless`, `cross_session_scroll`, `binary_invalidation`, `tracegate_v2`) × SWE-EVO (46 tasks) × 2 non-truncating models (`368` runs total), reporting per-model exact McNemar p-values and paired Harm/Gain rates. | Target Workshop / arXiv Preprint if only 1 model family or single-repo drifted results clear Gate 1. |

## 3. Hard Invariants Before Drafting LaTeX
- Never pool cross-model runs into a single McNemar test as the primary p-value; report per-model exact McNemar tests.
- Report `truncated_runs` and paired `Harm Rate` (`stateless=1, arm=0`) alongside `Rescue Rate` (`stateless=0, arm=1`) for every arm.
- All 2026 citations (`MemTrace`, `RSCB-MC`, `StateWise`, `NeurIPS 2026`, `SWE-EVO`, `MemDev-Bench`) must pass Layer 4 `/citation-audit`.
