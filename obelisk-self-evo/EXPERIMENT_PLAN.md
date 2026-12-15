# Experiment Plan: TraceGate (Obelisk Reference Implementation)

`[ARIS effort: max | assurance: submission | target: MemDev-Bench Stratified Evaluation]`
Hardware Constraint: Solo researcher, RTX 5060 Laptop (8 GB VRAM) + Frozen API LLM Budget (strictly training-free).

---

## 1. Claim-to-Evidence Map

| Claim ID | Exact Claim to Put in Paper | Required Evidence | Experiment Block |
| :--- | :--- | :--- | :--- |
| **C1** | Deterministic 3-field structured predicates (`PASS / ABSTAIN`) significantly reduce Harmful-Memory Regression Rate while preserving meaningful Reuse Coverage compared to Semantic/FTS5 RAG. | Fixed-trigger 2×2 matrix (`Resolved`, `Rescue`, `Harm`, `Coverage`, `Coverage–Harm Pareto Frontier`) on High-Relevance + Distractor strata. | **Block 1 (M1 Pilot)** & **Block 2 (M2 Main 2×2)** |
| **C2a** | Net-Recovery Span slicing preserves raw-trajectory step savings at matched token budget ($\le 600$ tokens) compared to prose summaries. | Row-wise comparison `(1,2) vs (1,1)` and `(2,2) vs (2,1)` on `Mean Steps` and `Input Tokens`. | **Block 2 (M2 Main 2×2)** |
| **C2b** | On drifted `witness_files`, zero-LLM representation degradation (stripping `net_edit_diff`, keeping `diagnostic_probes`) outperforms binary content-anchoring deletion, ungated injection, and matches/beats LLM Diff Judge (`2609.25130`) at zero gating LLM cost. | Stratified Drift vs. Fresh comparison across 4 drift policies (`No Check`, `Binary Delete`, `LLM Diff Judge`, `Edit-Stripping`). | **Block 3 (M3 Drift & Timing Ablations)** |
| **C3** | Episode-capped local error-persistence revocation ($k=2$) bounds repeat failures on stale spans without offline Docker/CI validation splits. | Longitudinal stale-span recurrence count and false-positive eviction rate on multi-task repo streams. | **Block 4 (M4 Longitudinal & Failure Analysis)** |

---

## 2. Run Order, Protocol & Pass/Kill Criteria

### Block 0 (`M0`): Deterministic Smoke & Unit Verification (CPU-Only, $0 API Cost)
- **Objective**: Verify `naivezip/obelisk` SQLite ingestion + TraceGate rule-based extractor (`{error_class, cmd_family, target_scope}`, `witness_files` intersection, `diagnostic_probes` $m=3$ filter, 600-token cap, provenance `PASS` self-check, `git diff` edit-stripping) on 10 synthetic/real local Obelisk sessions.
- **Pass / Kill Criterion**: 100% deterministic unit tests pass; 0 syntax/schema errors; provenance self-check passes 100% of valid recovery trajectories; edit-stripping removes 100% of diff hunks on modified `witness_files`.

### Block 1 (`M1`): 40-Task Calibration Pilot (Gate Before Scaling!)
- **Dataset**: 40 base tasks sampled from `MemDev-Bench` (`arXiv:2610.27524`) across 4–6 repositories (20 High-Relevance + 20 Distractor/Non-Reusable histories, strictly following MemDev-Bench closed-book information-isolation rules).
- **Arms**: `Stateless (Cell 0)` vs `Cell (1,1) RAG + Prose` vs `Cell (2,2) TraceGate`.
- **Mandatory Diagnostic Measurements**:
  1. **Predicate Trigger Rate (`1 - Abstain`)**: Must be $\ge 20\%$ on High-Relevance tasks and $\le 15\%$ on Distractor tasks (detects **Recall Collapse** early!).
  2. **Natural `witness_files` Drift Rate**: Measure exact fraction of triggered spans whose `witness_files` drifted between historical and target commits. *If natural drift rate $< 15\%$, explicitly oversample drifted commit pairs in M2 stratification so Block 3 has statistical power.*
  3. **Token Parity Check**: Verify mean hydrated span tokens $\approx$ prose summary tokens ($\le 600$ tokens).
- **Kill / Pivot Criterion**: If `Trigger Rate < 10%` on High-Relevance tasks (severe recall collapse), relax `target_scope` from exact file to parent package/directory before launching M2. If `Harm Rate(TraceGate) >= Harm Rate(RAG + Prose)`, halt and inspect failure logs before scaling.

### Block 2 (`M2`): Main De-Confounded 2×2 Evaluation (120–150 Stratified `MemDev-Bench` Tasks)
- **Dataset**: **120–150 stratified `MemDev-Bench` base tasks** (stratified across High-Relevance Fresh, High-Relevance Drifted, and Non-Reusable/Distractor histories; 2 frozen LLM backbones — e.g., 1 strong frontier model + 1 fast/mid-tier model, 1 primary seed across 120–150 tasks + 3-seed variance check on a 40-task core subset).
- **Fixed Trigger Timing**: All 4 cells in the 2×2 matrix trigger identically under **Lazy (Failure/Hotspot)** timing to eliminate timing confounding:
  - `Cell (0)`: Stateless No-Memory Baseline
  - `Cell (1,1)`: Semantic/FTS5 RAG × Prose Summary
  - `Cell (1,2)`: Semantic/FTS5 RAG × Net-Recovery Span
  - `Cell (2,1)`: Deterministic Structured Predicate × Prose Summary
  - `Cell (2,2)`: **TraceGate** (Deterministic Structured Predicate × Net-Recovery Span + Drift Degradation)
  - `External Baseline`: **Cross-Session Scroll** (ungated CodeAct `query(code)` over raw SQLite logs without predicate gating or drift degradation)
- **Metrics**: `Resolved (%)`, `Rescue Rate`, `Harm Rate`, `Net Gain (Rescue - Harm)`, `Reuse Coverage`, `Mean Steps`, `Total Input Tokens`, paired bootstrap 95% CIs (10,000 resamples).
- **Pass Criterion**: TraceGate achieves (a) statistically significant reduction in `Harm Rate` vs `Cell (1,1)` and `Cross-Session Scroll` on Distractor + Drifted strata, (b) positive `Net Gain` and step savings vs `Cell (0)` and `Cell (2,1)` on High-Relevance strata, and (c) dominates the **Coverage–Harm Pareto Frontier**.

### Block 3 (`M3`): Targeted 1D Ablations (On 60-Task Stratified Subset: 30 Fresh + 30 Drifted)
1. **Trigger Timing Ablation**: `Ambient (Session-Start, matched by target_scope + issue text)` vs `Lazy (Failure/Hotspot)`.
2. **Drift Policy Ablation** (directly testing Claim C2b):
   - `No Drift Check` (inject full edit diff even when drifted)
   - `Binary Content-Anchoring Delete` (drop span whenever `witness_files` changed)
   - `LLM Diff Judge` (`arXiv:2609.25130` style claim-relative LLM judge)
   - `TraceGate Edit-Stripping` (zero-LLM representation degradation)
3. **Fallback Ablation**: `Strict Predicate (PASS / ABSTAIN)` vs `+FTS5 Weak Fallback` (plotting Coverage vs Harm trade-off).

### Block 4 (`M4`): Longitudinal Revocation & Error Forensics
- Evaluate Auxiliary Claim C3 (`k=2` distinct-episode local revocation) on sequential multi-task repository chains where an API/build convention changes mid-stream; report **Repeat-Failure Bound**, **False-Positive Eviction Rate**, and qualitative failure taxonomy (silent semantic drift where files are untouched, late-triggering architectural dead-ends).

---

## 3. Compute & API Budget Estimate (Solo Researcher)
- **Local Compute**: CPU + SQLite + Docker/venv test runners on laptop (0 GPU training hours required).
- **API Budget Staging**:
  - `M0`: $0 (local deterministic unit tests).
  - `M1 (40 tasks × 3 arms = 120 runs)`: ~$15–$35 using mid-tier API models (e.g., Claude Sonnet / Gemini Flash / DeepSeek) — fast kill gate.
  - `M2 + M3 (120–150 tasks × 6 arms + 60-task ablations)`: ~$120–$250 total API budget (staged strictly *after* M1 passes).
