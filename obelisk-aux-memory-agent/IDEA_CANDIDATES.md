# Research Idea Candidates: Harness-Bounded Auxiliary Memory Agent over Obelisk

`[ARIS effort: balanced | assurance: draft]`
- **Provenance**: Cold-context adversarial scoring performed by a fresh independent subagent (`review_independence: "same-family"`, `acceptance_status: "provisional"`).
- **Grounded In**: `LIT_SURVEY.md` (15 verified 2025–2026 papers) + strict differentiation from sibling branch `aris/obelisk-harness-curator` (`Obelisk-Fold`).

## 1. Landscape Summary
Recent 2025–2026 literature reveals a sharp structural tension in coding-agent memory: static Turn-0 context files (`AGENTS.md`) raise cost >20% without improving pass rates (Gloaguen et al., 2026); anticipatory filesystem builders (`Librarian Agents`, COLM 2026) and sleep-time pre-computation (`Sleep-time Compute`, 2025) deliver large gains but assume static corpora with no Git-mutation invalidation; anchor-focused coding memory (`CoReMem`, Nov 2026) raises resolve-per-token by +41% but requires RL fine-tuning of the 27B actor; and type-blind summarization silently destroys hard constraints and temporal overrides (`Compaction Cliff`, CIKM 2026; `LAMARCK`, ICLR 2027 sub). Crucially, sibling branch `Obelisk-Fold` already owns synchronous Turn-0 1-shot push + deterministic AST/diff verification—meaning this branch must focus on **what the Auxiliary AI itself should be** to unlock genuinely orthogonal gains.

## 2. Ranked Evaluation Matrix (8 Orthogonal Candidates)

| Rank / Verdict | Candidate Idea | Novelty (vs. 2026 SOTA + Obelisk-Fold) | Feasibility | Pilot Clarity | Core Flaw / Kill Rationale |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **#1 KEEP** | **`Lazy-Scout`**: Signposted `<100-tok` Index + On-Demand Bounded Aux Agent | **4/5** | **5/5** | **5/5** | Tool-use under-triggering if index cues lack high-salience path/command triggers |
| **#2 KEEP** | **`Diff-Reactive Librarian`**: Git-Invalidated Incremental `.obelisk-view/` | **4/5** | **3/5** | **4/5** | Cascading or missed cross-file invalidations (config/Makefile/interface changes) |
| **#3 KEEP / Policy** | **`Anti-Pattern Guard`**: Verified Negative-Boundary Auxiliary Miner | **3/5** | **5/5** | **5/5** | Ghost warnings when a historical trap was fixed without deleting the anchored symbol |
| **MERGE** | **Type-Stratified Anchor-First Module** | 2/5 | 5/5 | 4/5 | Strong data representation (verbatim Constraint Ledger + anchor tuples), not a standalone agent architecture; merge into #1/#2 |
| **KILL (at T0)** | **3-Step Synchronous Turn-0 Micro-Agent (`Scout-LOO`)** | 3/5 | 4/5 | 3/5 | Pays 3 serial LLM calls of blocking Turn-0 latency on every session; move bounded loop into #1 (`Lazy-Scout`) |
| **KILL** | **Dual-Tier Offline + SLM Gatekeeper (`LightScout`)** | 2/5 | 3/5 | 4/5 | Direct port of `LightMem` (ACL 2026); local SLM serving is weaker/slower than `<10ms` deterministic Git/FTS5 routing |
| **KILL** | **Blind-Code-Verifier Repair Loop (`CodeMemFolder`)** | 2/5 | 5/5 | 4/5 | Incremental 2-round retry wrapper around sibling `Obelisk-Fold`; high sibling cannibalization risk |
| **KILL** | **Entropy-Gated Compute-Elastic Escalator** | 2/5 | 3/5 | 3/5 | Heuristic cascade router, not an auxiliary AI design; squishy thresholds overfit to tuning repos |

---

## 3. Detailed Cards (Top 3 Winning Directions)

### Winner 1: `Lazy-Scout` — Signposted Index + On-Demand Harness-Bounded Auxiliary Memory Agent
*(Synthesizes Candidate #7 + #3's bounded 3-step read-only tool loop + #1's anchor-tuple schema)*
- **Thesis**: Replacing synchronous Turn-0 push summaries with a deterministic `<100-token` Turn-0 *Awareness Index* paired with an on-demand, harness-bounded (max 3-step, read-only) Auxiliary Memory Agent tool (`ask_project_memory`) eliminates Turn-0 token bloat on clean tasks while achieving higher precision on hazard-bearing tasks because the auxiliary agent queries Obelisk using the main agent's live mid-session context (opened files, actual stderr) rather than an underspecified Turn-0 prompt.
- **Closest Prior Work & Exact Delta**:
  - vs. `Obelisk-Fold` (sibling) & `CoReMem` (`arXiv:2611.17316`): Shifts from **Turn-0 Push** (paying cost upfront on vague prompts) to **Signposted Pull** (zero LLM cost at Turn 0; aux agent runs only when main agent touches flagged areas) without RL fine-tuning the main actor.
  - vs. Pure MCP/Tool Memory (`AgeMem`, `MemGPT`): Solves the "unknown unknowns" problem via the deterministic `<100-token` Turn-0 Awareness Index so the main agent knows *which* files/commands have historical traps or active WIP.
- **Minimal Killer Pilot**: 4-arm controlled comparison on 30–50 sequential-commit coding tasks (e.g., ChainSWE or multi-PR repo replay):
  1. `B0`: No memory
  2. `B1`: Turn-0 Push (`Obelisk-Fold`, `<= 800 tokens`)
  3. `B2`: Pure Pull (`ask_project_memory` exposed, no Turn-0 index)
  4. `Ours`: `Lazy-Scout` (`<100-token` index + bounded 3-step aux agent tool)
  - *Metrics*: Resolve rate, total session tokens (aux + main), Turn-0 latency, and **invocation precision** (call rate on hazard-bearing vs. clean tasks).
- **Sharpest Failure Mode**: **Tool-use under-triggering** — confident frontier coding agents may ignore optional memory tools (`<15%` call rate on relevant tasks) unless the Turn-0 index uses concrete, high-salience file-path / command-prefix triggers.

### Winner 2: `Diff-Reactive Librarian` — Git-Invalidated Incremental Memory Filesystem (`.obelisk-view/`)
*(Synthesizes Candidate #2 + #1's verbatim Constraint Ledger)*
- **Thesis**: An offline Auxiliary Librarian AI that materializes a sparse `.obelisk-view/` virtual memory filesystem (verbatim `CONSTRAINTS.md` ledger + subsystem anchor cards) maintained via deterministic `git diff` impact invalidation achieves sub-linear re-synthesis cost per commit and near-zero stale-fact rate while letting the main coding agent navigate project memory natively using standard file tools.
- **Closest Prior Work & Exact Delta**:
  - vs. `Librarian Agents` (COLM 2026, `arXiv:2610.22273`): Extends anticipatory memory filesystems from static document corpora to **living, mutating Git repositories** without RL training, using incremental build-graph invalidation (*Make/Salsa semantics for agent memory*).
  - vs. `Letta Code` (`MemFS`): Replaces unverified LLM self-rewriting memory blocks with Git-diff-triggered surgical invalidation and AST/symbol provenance checks.
- **Minimal Killer Pilot**: Replay 10–20 sequential sessions across an evolving repo comparing: (a) Static Librarian (built once), (b) Full-Rebuild Librarian (re-built every session), (c) `Diff-Reactive Librarian`. Measure stale-fact rate vs. `HEAD`, offline re-synthesis tokens per commit (must be sub-linear vs. full rebuild), and downstream resolve/token.
- **Sharpest Failure Mode**: **Cascading vs. missed invalidations** — broad virtual cards dirty on every commit (collapsing to full rebuild), while overly narrow file-anchored cards miss semantic cross-file breaks (config/Makefile/interface changes).

### Winner 3: `Anti-Pattern Guard` — Verified Negative-Boundary Auxiliary Miner
*(Candidate #8 — viable as standalone empirical thesis or core curation policy ablation inside Winner 1)*
- **Thesis**: Suppressing 100% of positive architectural narration and specializing the Auxiliary AI exclusively to mine and verify counterfactual failure boundaries (stderr traps, reverted commits, repeated edit-fail cycles) from Obelisk outperforms general-purpose project summarization on both repeat-error reduction and resolve-per-token.
- **Closest Prior Work & Exact Delta**:
  - Operationalizes the negative findings of `Gloaguen et al. (2026)` (overviews hurt) and `Compaction Cliff (CIKM 2026)` (hard constraints have zero loss tolerance) into a strict **negative-only auxiliary mining policy** emitting `(trigger_context, failed_action, verified_symptom, executable_check)` guards.
- **Minimal Killer Pilot**: Clean 2x2 ablation on identical Obelisk trajectories under `<= 400 tokens`: (a) No memory, (b) Positive-only, (c) Negative-only (`Anti-Pattern Guard`), (d) Mixed (`Obelisk-Fold` default). Measure repeat-error rate, wasted turns, and pass rate.
- **Sharpest Failure Mode**: **Ghost warnings** — a failure fixed in session `t-1` without deleting the anchored symbol still passes syntactic verification and steers the main agent away from a now-valid solution.

---

## 4. Recommended Path Forward
- **Primary Recommendation (Highest ROI, Cleanest Delta from `Obelisk-Fold`)**: Lock **Winner 1 (`Lazy-Scout`)** as the branch's core architecture, and embed **Winner 3 (`Anti-Pattern Guard`)** as its primary curation-policy ablation (Negative-only vs. Mixed cards returned by `ask_project_memory`).
- **Alternative (Systems-Heavy Offline Track)**: Choose **Winner 2 (`Diff-Reactive Librarian`)** if the primary goal is an incremental invalidation systems paper (*Make/Salsa for coding-agent memory*) over multi-commit repo evolution.
