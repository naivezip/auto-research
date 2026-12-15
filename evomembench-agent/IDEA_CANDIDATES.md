# Idea Candidates, Cold-Context Review & Minimal Killer Pilot (EvoMemBench)

> **Review Provenance**: `review_independence: "same-family"` | `acceptance_status: "provisional"` (cold-context Gemini subagent reviewer, 2026-12-15). For true cross-family sign-off before full 6-dataset runs, re-run critique on an external model family.

## 1. Cold-Context Reviewer Scorecard (Initial 3 Candidates)

| Candidate | Novelty (1–5) | Scoop Risk | Publishability (1–5) | Feasibility (1–5) | Reviewer Verdict |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Idea 1: `RegimeGate`** (Tombstoning + Abstention Gate) | 2 / 5 | High | 2.5 / 5 | 5 / 5 | Alone looks like an overfitted band-aid overlapping Belief-Based Memory (`2606.22030`) & Compliance Trap (`2607.10608`) |
| **Idea 2: `DualTrack-Mem`** (Exact State Ledger + Precondition Rules) | 2.5 / 5 | Med–High | 3 / 5 | 4.5 / 5 | Overlaps ContraMem (`2608.22533`); raw app-name isolation trivially disables transfer and ignores Easy/128K regression |
| **Idea 3: Failure-Triggered / Retry-Gated** | 1 / 5 | High (Scooped) | 1.5 / 5 | 4 / 5 | **Scooped** by Compliance Trap (`2607.10608`) retry-on-fail; fails on single-turn Hard tasks (`CROSSEP-KNOW Hard`) -> **demote to baseline** |

## 2. Recommended Unified Architecture: **Validity-Scoped, Context-Residual Memory** (`ContractMem` / `ScopeMem`)

Instead of stitching disconnected heuristics, unify around **one formal primitive** answering EvoMemBench Section 6 (*"selectively using memory when beneficial, and adapting memory forms to the reusable structure of each task"*):

### Single Unified Memory Schema
Every stored memory unit is a typed contract:
`(scope_key, preconditions, payload, version, authority)`
1. **State / Fact Entries**: Canonical `(entity, slot)` scope key + monotonic `version` + **zero-compression exact payload** (exact tool arguments, entity bindings, or fact values). Updating `(entity, slot)` deterministically supersedes prior versions at read time (fixing `INEP-KNOW` revision and `INEP-EXEC` 16K/32K compression loss).
2. **Procedural / Rule Entries**: Scoped by **environment/tool affordance preconditions** (required tool schemas, state transitions, or rule invariants — not brittle raw app names), enabling positive transfer when affordances overlap while blocking catastrophic negative transfer (`ACE`'s 54% -> 14% Trading Bots collapse & ALFWorld cross-env transfer).

### Single Principled Utilization Gate (`Context-Residual & Authority-Dominated Utilization`)
1. **Scope & Version Verification**: Filter candidates strictly to unsuperseded versions whose `preconditions` unify with the active environment/toolset.
2. **Active-Context Dominance**: If the active uncompressed context contradicts a retrieved memory on the same `scope_key`, **active context wins** (proactively preventing *The Compliance Trap* without waiting for an execution crash).
3. **Context-Residual Abstention**: If the active window is untruncated and already covers the required slots/evidence (`CROSSEP-KNOW Easy`, `INEP-EXEC 128K`), **abstain** and inject only *residual* cross-episode knowledge not derivable from the current window.

### What Is Cut Ruthlessly
- No RL training (unlike `MemAgent`/`MemoBrain`).
- No multi-model contrast (unlike `ContraMem`).
- No reactive retry-on-fail in our method (demoted to a mandatory baseline).
- No lossy short-term LLM summarization or heavy GraphRAG/blackboard infra.

## 3. Exact Minimal Killer Pilot (3 Surgical Slices on DeepSeek-V3.2)

Run ONLY these 3 slices before spending API budget on the full 6-dataset sweep:

### Baselines
1. **No-Memory** (`DeepSeek-V3.2`)
2. **Best Published Reference per Slice**: `BM25` (Revision), `ACE` (CL-Bench Hard & Trading Bots), `ReasoningBank` (Tool/Exec)
3. **Compliance Trap Retry-on-Fail Wrapper** (on top of `ACE` / `BM25`)
4. **Ablation (`Ours w/o Scope & Residual Gate`)**: Unconditional injection of the exact same store

### Hard Go / No-Go Numeric Thresholds

| Pilot Slice | EvoMemBench Anchors (DeepSeek-V3.2) | **GO Threshold (Must Hit All)** | **NO-GO Kill Trigger** |
| :--- | :--- | :--- | :--- |
| **1. `INEP-KNOW` Revision** (`FC-SH`, `FC-MH`) | No-Mem: `65.0%` / `10.0%`<br>Best Mem (`BM25`): `54.0%` / `7.0%` | **`FC-SH >= 65.0%`** AND **`FC-MH >= 10.0%`** (match/beat No-Mem; `>= +11 pts` over `BM25` on `FC-SH`) | `FC-SH < 60.0%` OR `FC-MH < 8.0%` |
| **2. `CROSSEP-KNOW`** (`Easy` & `Hard`) | No-Mem: `52.1%` / `0.0%`<br>Best Easy Mem: `50.0%`; `ACE`: `44.8%` / `13.0%` | **`Easy >= 51.5%`** AND **`Hard >= 12.0%`** simultaneously; beat Retry-on-Fail on Hard by **`>= +5.0 pts`** | `Easy < 49.0%` OR `Hard < 8.0%` |
| **3. `CROSSEP-EXEC`** (`Trading Bots` + `ALFWorld X-Env`) | No-Mem Trading Bots: `54.0%`<br>`ACE` Trading Bots: `14.0%` | **`Trading Bots >= 56.0%`** AND **`ALFWorld X-Env >= No-Mem`** (zero negative transfer; `>= +3.0 pts` over un-gated ablation) | `Trading Bots < 54.0%` OR negative transfer vs. No-Mem on ALFWorld |
