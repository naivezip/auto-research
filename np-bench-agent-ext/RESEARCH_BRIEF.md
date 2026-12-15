# Research Brief: Extending Parallel Coding Agents Beyond NP-Bench (arXiv:2610.07261)

## Problem & Motivation
- **Anchor paper**: *Verifying Coordination in Parallel Coding Agents: NP-Bench and a Scheduling Planner* (`arXiv:2610.07261`, Oct 5, 2026; repo `sumanyumuku98/Nerveplane`).
- **Core bottleneck**: NP-Bench demonstrates that static disjoint-scope partitioning + topological merge ordering (`C1-PLAN`) dominates no coordination (`C0`) and vague reactive warnings (`C1-DETECT`) on clean-tree integration (`CTSR`), but only under **hand-seeded oracle scopes** (`touches`/`consumes`), **static plans** (no mid-flight drift handling), **advisory compliance**, and **micro-scenarios** (9 scripted 3–5 line TypeScript files + 1 live invoice migration).
- **Unresolved 2026 tension across parallel-agent literature**:
  - Upfront prose design docs fail to close the ~30% coordination penalty (`CooperBench`, COLM 2026).
  - Pre-write fail-closed admission aborts early and wastes coder cost under scope drift (`Claim Plane`, `2608.00947`).
  - Passive peer messaging fails because agents miss *when/how* to read and act on messages (`ParallACT`, `2611.00314`).
  - Yet an exact description of a peer's concurrent change recovers 82%–93% of semantic integration failures (`STALE`, EXPRESS '26), while online non-oracle delivery remains untested and `NP-Bench` leaves Timing vs. Specificity confounded.

## Target Venue & Scope
- **Primary venues**: FSE / ASE 2027 (Software Engineering + LLM Agents, systems + empirical rigor) or ACL / ICML 2027 (AI Agents).
- **Evaluation suite**: Existing public benchmarks — `NP-Bench` (resolving its `C1-DETECT` vs `C1-PLAN` confound) + `STALE` (real-repo semantic PR conflicts) + `Claim Plane`'s 30 frozen `CooperBench` pairs (direct cost/abort comparison).
- **Compute constraints**: Solo researcher, LLM API + CPU sandbox (no large GPU cluster). Training-free, deterministic/zero-LLM tool-boundary mechanism.

## Starting Assets
- **Anchor repo**: `github.com/sumanyumuku98/Nerveplane` (`experiments/coordination-evals/`).
- **Reusable internal asset**: `obelisk-self-evo/tracegate` (deterministic zero-LLM mid-session execution-trace gating).
- **Branch**: `naivezip/auto-research` -> `aris/np-bench-agent-ext`.
