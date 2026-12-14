# Novelty Check: `Lazy-Scout` + `Anti-Pattern Guard`

`[ARIS effort: balanced | assurance: draft]`
- **Overall Novelty Verdict (Initial v0)**: `NEEDS_REPOSITIONING` $\rightarrow$ **Repositioned into 2 Sharp Scientific Questions (v1)**
- **Reviewer Provenance**: Fresh cold-context independent subagent (`review_independence: "same-family"`, `acceptance_status: "provisional"`).

## 1. Atomic Claims Audited
- **C1 (Signposted Pull)**: Zero-LLM deterministic `<100-token` Turn-0 Awareness Index (from causally valid Obelisk history) + on-demand `ask_project_memory` tool eliminates Turn-0 bloat on clean tasks while resolving under-triggering of pure pull tools.
- **C2 (Mid-Session Grounded Bounded Aux Agent)**: Invoking a max-3-step, read-only, Git-DAG-filtered Auxiliary Memory Agent *mid-session* using live context (opened files, actual stderr) beats Turn-0 push over underspecified prompts.
- **C3 (Mechanical Repo-Oracle Gate)** *(Demoted in v1)*: Deterministic observed-provenance + live AST/path + `git diff` freshness gate (`<=400 tokens`) — **repositioned as shared experimental infrastructure** inherited from sibling `Obelisk-Fold` / `CoReMem`, NOT a standalone novelty claim.
- **C4 (Mutable-Codebase Memory Polarity — `Anti-Pattern Guard` Ablation)**: 2×2 factorial test under matched `<=400-token` budgets and polarity-matched signposts, testing whether mutable-code staleness reverses the NeurIPS 2026 tool-use polarity finding (`arXiv:2611.33612`, Combined > Failure-only).

## 2. Closest Prior Work Overlap Table

| Prior Work | Venue / Year | Direct Overlap with `Lazy-Scout` | Exact Technical Delta | Positioning Guardrail |
| :--- | :--- | :--- | :--- | :--- |
| **`Obelisk-Fold`** (Sibling branch) | Internal (`aris/obelisk-harness-curator`) | Git-DAG causal FTS5, small LLM curator, AST/diff Verify-Before-Inject | Shifts from Turn-0 Push (`<=800` tok) to `<100`-tok Turn-0 signpost + mid-session 3-step pull (`<=400` tok) + polarity ablation | Explicitly credit `Obelisk-Fold` for the Repo-Oracle verification gate; do not claim C3 as new |
| **Claude Code Progressive Disclosure** (`MEMORY.md`, `.claude/rules/`, `SKILL.md`) | Industry (2026) | `<100`-token Turn-0 index + progressive on-demand loading + path-scoped triggers | Signposts are deterministically mined from raw execution trajectories + Git DAG (not static Markdown) and backed by a bounded 3-step aux agent | Position against static rules on **code drift** and **zero manual curation** |
| **Memory as Infrastructure** (Helwig) | `arXiv:2609.05510` (Aug 2026) | One-line-per-memory index, negative invariant files (`DO-NOT-REBUILD`), injection telemetry | Automated trajectory mining + active bounded aux agent + multi-repo controlled eval (vs. single-repo static Markdown) | Adopt Helwig's **denominator-complete `would-have-fired` telemetry** as our measurement standard |
| **MUSE** | `arXiv:2610.38332` (Oct 2026) | Mid-session runtime memory triggered by live code ops & errors | Signposted pull with active 3-step search over raw trajectories + Git-DAG/AST gate (vs. push over pre-built multi-level store) | Strictly stratify **proactive** (pre-error) vs. **reactive** (post-error) calls so `Lazy-Scout` does not collapse into reactive error injection |
| **CoReMem** (Li et al.) | `arXiv:2611.17316` (Nov 2026) | Repo anchors + executable checks carry cross-session coding memory value (+41% resolve/token) | Training-free harness + aux agent on frozen frontier models (vs. on-policy RL fine-tuning of 27B actor) | Frame `Lazy-Scout` as the zero-RL systems realization of CoReMem's anchor-valuation insight |
| **Memory Polarity Study** | NeurIPS 2026W (`arXiv:2611.33612`) | Exact 2×2 factorial design (None / Failure / Success / Combined) | Tests whether **mutable codebases** under strict token caps reverse the tool-use finding (Combined > Failure-only) | Treat C4 as an open, falsifiable empirical hypothesis—never rig signposts in favor of Negative-Only |

## 3. Repositioned Thesis & Differentiation Strategy
To avoid incrementalism flags at ICSE / FSE / NeurIPS, the paper centers strictly on **two falsifiable questions** (while treating the deterministic AST/diff gate as shared infrastructure):
1. **Timing & Initiation (C1 + C2)**: On a **50/50 mixed clean/hazard task distribution** accounting for **full round-trip cost** (including extra main-agent tool turns), does *signposted mid-session pull* over raw Git-DAG trajectories outperform both Turn-0 Push (`Obelisk-Fold`) and un-signposted Pure Pull?
2. **Polarity in Mutable Codebases (C4)**: Under matched `<=400`-token caps and polarity-matched signposts, do negative counterfactual failure boundaries (`Anti-Pattern Guard`) beat or match positive/mixed memory—testing whether code churn reverses `arXiv:2611.33612`?
