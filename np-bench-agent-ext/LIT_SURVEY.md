# Literature Survey: Parallel Coding Agent Coordination (Dec 2026)

## Mechanism Taxonomy

### 1. Proactive Static Scheduling & Task Partitioning
- **NP-Bench / Nerveplane** (Muku, `arXiv:2610.07261`, Oct 2026): Local-first daemon + MCP surface + static planner (Kahn topological sort + greedy graph coloring on hand-seeded file scopes `σ(w)` and consumed contracts `c(w)`). Tier A (9 scripted scenarios): CTSR 1/9 -> 4/9 -> 9/9, conflicts 13 -> 12 -> 0. Tier B (live contract migration, fan-out N=2,4,8, same-file scope leakage, 1-fact memory): CTSR 0.00 -> 1.00 (Opus 4.8 K=15, GPT-5-Codex K=5), 0.60 (Haiku 4.5 K=5). *Gaps*: hand-seeded scopes, static plan, advisory compliance, confounded timing vs. specificity, micro-scenarios.
- **Co-Coder** (`arXiv:2606.00953`, May 2026): Cohesion-aware task partitioning on a weighted dependency graph balancing critical-path latency and coupling cost (+14.0% pass rate on CodeProjectEval vs. sequential, -52% latency, -35% cost). *Gap*: static up-front partitioning only.
- **CodeTeam** (cited in `2607.00041`): Machine-checkable contracts, file ownership, and dependency-aware scheduling for repo construction.

### 2. Pre-Write Admission, Dynamic Scope & Concurrency Control
- **Claim Plane** (Nikolaev, `arXiv:2607.21909` Jul 2026 & `arXiv:2608.00947` Aug 2026): Enforceable `ChangeIntent` splitting committed vs. contingent scope with atomic dynamic promotion, OS locks, and fencing. Confirmatory study on 30 frozen CooperBench pairs (`2608.00947`) shows dynamic arm frequently terminates early (fail-closed) with wasted coder cost.
- **ATM** (`arXiv:2607.00041`, Jul 2026): Pre-write code-region admission layer using atoms/atom maps before shared-worktree mutation; leaves residual semantic conflicts to downstream validators.
- **STORM** (`arXiv:2605.20563`, May 2026): Write-time optimistic concurrency control (rejects direct conflicts and stale read-dependency writes, grants short reservations) + structured intent comments in code. Outperforms single-agent and GitWorktree on Commit0-Lite (82.5% macro / 46.2% weighted) and PaperBench (74.1).
- **Geng & Neubig** (`arXiv:2603.21489`, Mar 2026): Asynchronous SWE agents using branch-and-merge coordination over isolated worktrees.
- **Position: MAS Should Prioritize Concurrency Control** (`arXiv:2608.18092`, Jun 2026): Advocates orthogonal concurrency control (branch-per-subtask gated by semantic validation and history-based isolation checkers).

### 3. Semantic Coordination Benchmarks
- **CooperBench** (Khatua et al., `arXiv:2601.13295`, COLM 2026): 600+ real-repo collaborative tasks; ~30% coordination penalty vs. solo. Communication reduces merge conflicts but fails to close cooperation gap; shared upfront design docs also fail.
- **Passes Alone, Fails Together / STALE** (Xia, Wu, Park, `arXiv:2609.25396`, EXPRESS '26): Real-repo semantic conflict benchmark (Django, SymPy, xarray, seaborn). 105/108 blind runs interfere despite clean git merge; oracle description of completed peer change recovers 82% (93% on clean merges). Online messages generated *during* parallel work remain untested.
- **ParallACT** (`arXiv:2611.00314`, Oct 2026): Decentralized multi-agent coordination benchmark showing agents know *what* to communicate but fail at *how/when* to read and act on messages.

## Comparison Table

| Paper | Year/Venue | Core Mechanism | Scope Granularity | Runtime Drift Handling | Real-Repo Eval? | Key Limitation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **NP-Bench / Nerveplane** | Oct 2026 (arXiv) | Static Kahn + coloring + passive git poll | Hand-seeded file/contract | None | No (9 micro-scenarios) | Oracle scopes, confounded ablation |
| **Co-Coder** | May 2026 (arXiv) | Weighted dependency graph partitioning | Static task/file | None | Yes (DevEval, CodeProjectEval) | Static up-front only |
| **STORM** | May 2026 (arXiv) | Write-time OCC + intent comments | File-level read/write | Retry on reject | Yes (Commit0, PaperBench) | File-level, prose intent comments |
| **Claim Plane** | Jul–Aug 2026 (arXiv) | Committed/contingent ChangeIntent + promote | Path / bounded region | Fail-closed abort | Yes (30 CooperBench pairs) | Aborts on drift, wasted cost |
| **ATM** | Jul 2026 (arXiv) | Pre-write code-region atom admission | Bounded file region | None | Yes | Residual semantic conflicts |
| **STALE** | Sep 2026 (EXPRESS '26) | Semantic conflict benchmark + oracle msg | PR-pair | N/A (eval) | Yes (Django/SymPy/etc.) | Online non-oracle coord untested |
| **CooperBench** | COLM 2026 | 600+ real-repo 2-agent tasks | Repo features | N/A (eval) | Yes | Prose design docs fail |
| **ParallACT** | Oct 2026 (arXiv) | Decentralized communication benchmark | Repo tasks | N/A (eval) | Yes | Agents fail read/act timing |
