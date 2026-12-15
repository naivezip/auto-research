# Research Brief: Harness-Bounded Auxiliary Memory Agent over Obelisk (`Obelisk-Scout`)

`[ARIS effort: balanced | assurance: draft]`
- **Branch**: `aris/obelisk-aux-memory-agent` (branched from `main` in `naivezip/auto-research`)
- **Substrate**: `naivezip/obelisk` (`~/.obelisk/obelisk.sqlite` SQLite FTS5 execution trajectories + live Git DAG/working tree)
- **Relation to Sibling Branches**:
  - `aris/obelisk-tracegate`: Reactive, zero-LLM, mid-session error-recovery gating.
  - `aris/obelisk-harness-curator` (Obelisk-Fold): Proactive Turn-0 injection focused on the **deterministic verification harness**, treating the LLM layer as an untrusted black-box 1-shot projector.
  - **`aris/obelisk-aux-memory-agent` (This Branch)**: Shifts the primary research focus onto **designing the Auxiliary AI itself**—specifically how to architect a **Harness-Bounded Auxiliary Memory Agent / Module** that actively screens, cross-checks, and distills project-critical state from Obelisk at session start (Turn 0) without incurring the latency, cost, or hallucination blowup of unconstrained memory agents.

## 1. Problem & Motivation
When a coding agent starts a new session on an ongoing software repository, it faces a sharp **Cold-Start Context Dilemma**:
1. **Static Project Summaries Fail**: Hand-written or static `AGENTS.md` / `CLAUDE.md` files go stale quickly and impose a Turn-0 token/step tax without reliably improving solve rates.
2. **One-Shot Lexical Projection Misses Underspecified Intent**: A stateless 1-shot summarizer over raw SQLite FTS5 hits breaks down when the user's opening prompt is brief or underspecified (e.g., *"continue fixing the auth refactor"* or *"prepare the release"*), because relevant architectural invariants, recent blockers, and cross-file constraints do not share surface keywords with the prompt.
3. **Unconstrained Memory Agents Blow Up Cost & Drift**: Giving a full ReAct memory agent open-ended tool loops over raw logs introduces high Turn-0 latency, redundant reads, and unverified hallucinations (confabulating stale paths or abandoned-branch decisions).

## 2. Core Research Question
> **How should an auxiliary AI memory component be architected—between a stateless screening module and a bounded multi-step memory agent—under deterministic harness constraints so that a main coding agent achieves high Turn-0 project situational awareness at strictly bounded latency, token, and drift budgets?**

## 3. Target Venue & Scope
- **Target Venue**: ICSE / FSE / NeurIPS (Agent Systems & Software Engineering)
- **Evaluation Regimes**:
  - Multi-session coding trajectories with evolving Git histories, branch switches, refactors, and underspecified follow-up prompts.
  - Key metrics: Turn-0 situational awareness (first-edit accuracy, wasted exploration turns), end-to-end task pass rate, total cost/latency (aux + main), abstention precision, and stale-injection rate.
- **Compute / Model Constraints**: Auxiliary AI must run on a **small/fast model tier** (e.g., Flash/Haiku/8B–14B class) with hard step and token ceilings so its overhead is strictly amortized by main-agent savings.

## 4. Literature Anchors (Verified)
- **A-MEM** (Xu et al., NeurIPS 2025, `arXiv:2502.12110`): Zettelkasten-style dynamic note construction and linking; highlights LLM call overhead per memory op.
- **Sleep-time Compute** (2025) & **Scaling Proactive Compute** (`arXiv:2612.00191`, 2026): Shifting memory consolidation/anticipation out of the critical inference path.
- **MemFolder** (`arXiv:2611.26427`, Nov 2026): Structure-guided planner–compressor–verifier folding under explicit budgets.
- **CoReMem** (`arXiv:2611.17316`, Nov 2026): Cost-internalizing memory for successive coding tasks.
- **CAMG-RL** (`arXiv:2609.34422`, Sep 2026): Long-horizon coding-agent filesystem memory post-training.
- **AgeMem** (ACL 2026): Treating memory operations (`store/retrieve/update/summarize/discard`) as callable tools.
