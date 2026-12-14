# Experiment Plan: `Lazy-Scout` & Mutable-Codebase Memory Polarity (`Anti-Pattern Guard`)

`[ARIS effort: balanced | assurance: draft]`
- **Evaluation Type**: `real_gt` (executable repository test suites on sequential-commit coding tasks; M0 uses deterministic synthetic Git+SQLite fixtures labeled `synthetic_proxy`)
- **Primary Benchmark Distribution**: **50/50 Mixed Base-Rate Split** (`N = 40–60` sequential coding tasks across multi-commit repos, e.g., ChainSWE / multi-PR replay with recorded Obelisk trajectories):
  - **50% Hazard-Bearing Tasks**: Causally valid Obelisk history contains a genuine, live trap, non-standard convention, or verified pattern relevant to the target files.
  - **50% Clean Tasks**: Obelisk contains unrelated repo history (0 relevant hazards for the current task), testing Turn-0 savings and false-trigger overhead.

## 1. Claim Map

| Claim ID | Exact Claim to Put in Paper | Required Evidence | Experiment Block |
| :--- | :--- | :--- | :--- |
| **C1** | `<100`-tok Git-DAG signposts solve pure-pull under-triggering while avoiding Turn-0 push bloat on clean tasks | Higher proactive trigger rate & resolve rate vs. `Pure Pull`; lower end-to-end USD/tokens vs. `Obelisk-Fold` on 50/50 split | Block 2 (6-Arm Main Matrix) |
| **C2** | Mid-session grounded 3-step Auxiliary Memory Agent outperforms Turn-0 push and 1-shot pull on underspecified tasks | Higher first-attempt failure prevention & resolve/USD vs. `Obelisk-Fold` and `1-Shot Pull` diagnostic | Block 2 + Block 3A (1-Shot vs. 3-Step Diagnostic) |
| **C4** | Under matched `<=400`-tok caps and polarity-matched signposts, negative failure boundaries (`Anti-Pattern Guard`) match or outperform positive/mixed memory on repeat-error prevention and resolve/USD in mutable codebases | Controlled 2×2 polarity comparison (`No Memory` / `Positive-Only` / `Negative-Only` / `Anchored-Mixed`) with paired significance across seeds | Block 2 (Arms 1, 4, 5, 6) |
| **C-Guard** | Diff-Conditioned Ghost Tagging suppresses patched bugs (`FIXED_IN_CODE`) while preserving live caller-workaround traps | Precision/recall of ghost-tagger on labeled commit-evolution pairs vs. naive "drop on any later pass" | Block 1 (M0) + Block 3B (Ghost-Tagging Ablation) |

---

## 2. Mandatory Primary Metrics (Denominator-Complete)
Following Helwig (`arXiv:2609.05510`), every run logs denominator-complete telemetry:
1. **Task Resolve Rate** (`pass@1` on repo test suite).
2. **End-to-End Cost & Latency**: Total main-agent + auxiliary-agent tokens and USD (**explicitly including extra main-agent tool-call turns**), plus wall-clock seconds.
3. **Injection Telemetry**: Proactive trigger rate (`recent_error is None`), reactive trigger rate (`recent_error is not None`), gate-pass rate, abstention rate, and trigger precision/recall across Hazard-Bearing vs. Clean tasks.
4. **First-Attempt Failure Prevention Rate**: Fraction of Hazard-Bearing tasks where a proactive call prevents the historical failure mode on the first test/command execution (reported strictly separate from post-error reactive recovery).

---

## 3. Experiment Blocks

### Block 0 (`M0`): Deterministic Sandbox Spine & Smoke Tests (`synthetic_proxy`)
- **Objective**: Verify zero-bug mechanics in the cloud sandbox before spending LLM API budget.
- **Tests**:
  1. Git DAG ancestry filter blocks unmerged/abandoned branch events.
  2. Polarity-matched Stage 0 signposts stay `<=100 tokens` and emit `0 tokens` on clean repos.
  3. Bounded 3-step FSM locks Step 3 to `{emit_cards, abstain}`.
  4. Observed-provenance ledger rejects fabricated `evidence_event_id`.
  5. Diff-Conditioned Ghost Tagging correctly separates `FIXED_IN_CODE` (drop) vs. `[TRAP — prior workaround passed]` (keep) vs. `[ACTIVE_HAZARD]` (keep).
- **Pass Criterion**: 100% deterministic unit tests pass on synthetic Git + Obelisk SQLite fixtures.

### Block 1 (`M1`): Baseline Reproduction (`No Memory` + `Obelisk-Fold` Push + `Pure Pull`)
- **Objective**: Anchor lower bound, Turn-0 push baseline, and un-signposted pull baseline on the 50/50 mixed split.
- **Seeds & Protocol**: `3` seeds (or `3` independent rollouts at `temp=0.2`), identical main coding agent backbone (frozen frontier model) and identical neutral tool-use prompt across pull arms.

### Block 2 (`M2`): Minimal 6-Arm Controlled Matrix (Tests C1, C2, C4)
All 6 arms run on the exact same 50/50 mixed split (`N=40–60` tasks, `3` seeds):

| Arm | Turn-0 Injection | Pull Tool (`ask_project_memory`) | Aux Agent Curation Policy | Token Cap | Isolates |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. `No Memory`** | None (`0` tok) | None | N/A | `0` | Cold-start baseline |
| **2. `Obelisk-Fold` (Push)** | Synchronous Push | None | Mixed (1-shot) | `<=800` | Turn-0 Push baseline |
| **3. `Pure Pull`** | None (`0` tok) | Always registered | Anchored-Mixed (3-step) | `<=400` | Isolates Stage 0 signpost lift (C1) |
| **4. `Lazy-Scout: Positive-Only`** | `[PATTERN]` signposts (`<=100`) | Always registered | Positive-Only (3-step) | `<=400` | Polarity arm (C4) |
| **5. `Lazy-Scout: Negative-Only`** | `[HAZARD]` signposts (`<=100`) | Always registered | Negative-Only (`Anti-Pattern Guard`) | `<=400` | Polarity arm (C4) |
| **6. `Lazy-Scout: Anchored-Mixed`** | Mixed signposts (`<=100`) | Always registered | Anchored-Mixed (3-step) | `<=400` | Full `Lazy-Scout` (C1+C2+C4) |

- **Pass / Kill Criteria**:
  - **C1 Pass**: `Lazy-Scout` achieves `>= +20pp` proactive trigger rate on Hazard-Bearing tasks vs. `Pure Pull` while keeping false-trigger rate `<15%` on Clean tasks, and beats `Obelisk-Fold` on end-to-end USD/resolved-task across the 50/50 split.
  - **C1 Kill**: If proactive trigger rate on Hazard-Bearing tasks is `<15%` (tool under-triggering) OR extra main-agent turn cost makes end-to-end USD worse than `Obelisk-Fold` on the 50/50 split.
  - **C4 Pass/Insight**: Quantify exact precision/recall/cost crossover between Arms 4, 5, and 6—reporting honestly whether `Negative-Only` dominates or whether `Anchored-Mixed` replicates `arXiv:2611.33612` in mutable codebases.

### Block 3 (`M3`): Targeted Diagnostics & Ablations
- **Block 3A (`1-Shot Pull` vs. `3-Step Aux Agent`)**: On the Hazard-Bearing subset (`N=20–30`), replace the 3-step Auxiliary Memory Agent inside `ask_project_memory` with a 1-shot FTS5-to-card call to verify whether bounded multi-step traversal actually improves recall/precision over 1-shot mid-session retrieval (C2).
- **Block 3B (`Proactive-Only` vs. `Reactive-Only`)**: Remove `recent_error` from `ask_project_memory` (Proactive-Only) vs. remove Stage 0 signposts and allow calls only on `recent_error` (Reactive-Only) to cleanly separate proactive prevention from `TraceGate`-style recovery.
- **Block 3C (Diff-Conditioned Ghost Tagging vs. Naive Drop)**: Compare precision/recall of `FIXED_IN_CODE` vs. `[TRAP — prior workaround passed]` against naive "drop any failure followed by exit 0".

---

## 4. Run Order & Compute Budget
1. **M0 Sanity (Cloud Sandbox, Free, ~10 min)**: Implement `obelisk-aux-memory-agent/src/lazy_scout.py` + deterministic pytest suite on synthetic Git + Obelisk SQLite fixtures.
2. **M1 Pilot Subset (Local/API, `N=10` mixed tasks, 1 seed)**: Verify proactive trigger rate (`>=15%` gate) and end-to-end USD accounting before scaling.
3. **M2 Full 6-Arm Matrix (`N=40–60` tasks, 3 seeds)**: Execute via local runner against live repos + Obelisk DB.
4. **M3 Diagnostics (`3A`, `3B`, `3C`)**: Run after M2 passes `/result-to-claim`.
