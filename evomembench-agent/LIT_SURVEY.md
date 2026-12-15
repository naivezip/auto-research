# Literature Survey: Self-Evolving Agent Memory & Conflicting Memory (Dec 2026)

## 1. Anchor Benchmark: EvoMemBench (NeurIPS 2026 E&D, `arXiv:2605.18421v3`)

| Setting | Dataset | Source / Domains (#Samples) | Key Backbone Floor (DeepSeek-V3.2) | Best Memory System (DeepSeek-V3.2) | Core Bottleneck |
| :--- | :--- | :--- | :--- | :--- | :--- |
| In-Ep Knowledge | `INEP-KNOW` | MemoryAgentBench: Accurate Retrieval (1000), Selective Forgetting (200) | FC-SH 65.0% / FC-MH 10.0% | BM25 54.0% / 7.0% (**all hurt**) | Revision & contradiction overwriting |
| In-Ep Execution | `INEP-EXEC` | Reconstructed BFCL-MultiTurn-LongContext (200; 16K–128K) | 16K 28.5% / 32K 35.5% / 64K 45.3% / 128K 39.5% | ReasoningBank 43.0/49.5/47.1/48.0; AWM 53.1 (64K) | Lossy compression drops exact args; 128K noise |
| Cross-Ep Knowledge | `CROSSEP-KNOW` | CL-Bench contexts `>=5` eps (884; Easy/Med/Hard) | Easy 52.1% / Med 12.6% / Hard 0.0% | Easy: Qwen3-Emb 50.0% (**all hurt**); Hard: ACE 13.0% | Easy-task prompt bias vs. Hard-task rule reuse |
| Cross-Ep Execution | `CROSSEP-TOOL` | Reconstructed BFCL-MultiTurn-Base (200) | Trading Bots 54.0% (Overall rank 13.5) | Qwen3-Emb (rank 4.0), ReasoningBank (rank 4.8) | ACE collapses to 14.0% on Trading Bots |
| Cross-Ep Execution | `CROSSEP-WEB` | xbench-DeepSearch (100), WebWalkerQA (170) | 74.0% / 61.2% | Mem0 (rank 4.0), ReasoningBank (rank 4.5) | Evidence & verification persistence |
| Cross-Ep Execution | `CROSSEP-EMB` | ALFWorld 6 categories (200) + Cross-Env Transfer | Overall rank 10.0 | A-MEM (rank 1.8), AgentKB (4.2), AWM (4.3) | Negative cross-environment transfer |

## 2. Late-2026 Competing Methods & Overlap Map

| Paper | Venue / Date | Core Mechanism | Direct Overlap & Exact Delta for Our Work |
| :--- | :--- | :--- | :--- |
| **The Compliance Trap** (`arXiv:2607.10608`, Chen, Bai, Yuille) | NeurIPS 2026 | Diagnoses memory *consumption* via E-P-R framework; shows conflicting memory collapses success to 17–31% (worse on stronger models); proposes reactive **retry-on-fail** injection | **Do NOT claim retry-on-fail as novel** — treat it as a mandatory baseline! Retry-on-fail is *reactive* (waits for failure) and cannot fire on single-turn knowledge tasks (`CROSSEP-KNOW Hard`). Our gate is *proactive* at the `utilize()` boundary. |
| **Belief-Based Agent Memory** (`arXiv:2606.22030`, Singh) | Jun–Aug 2026 (arXiv) | Probabilistic belief-updating with reliability-conditional updates & provenance-capped poisoning defense | Targets probabilistic text conflicts only; does not handle lossless execution-state ledgers, affordance-scoped procedural rules, or Easy/128K context-residual abstention. |
| **ContraMem** (`arXiv:2608.22533`) | Aug 2026 (arXiv) | Cross-model behavioral contrast distilling app-level Function Cards + task-level Skill Cards (GAIA2/ARE, AppWorld) | Requires multi-model offline contrast and targets tool-procedural memory only; does not address in-episode revision, context-residual abstention, or unified 4-axis EvoMemBench. |
| **SEPM** (`arXiv:2610.14515`) | Oct 2026 (arXiv) | Multi-agent procedural memory grounded in task dependency graphs on a shared blackboard (ALFWorld, WebArena, OfficeBench) | Multi-agent task-graph orchestration; heavy blackboard machinery, does not solve single-agent Easy/128K regression or fact revision. |
| **ACE** (`ICLR 2026`) / **ReasoningBank** (`ICLR 2026`) / **MemEvolve** (`2512.18746`) | 2025–2026 | Playbook evolution / reasoning memory / meta-evolution (all already benchmarked in EvoMemBench) | Already shown in EvoMemBench Tables 3–6 to regress on Easy (`ACE` 44.8%, `ReasoningBank` 42.7%), collapse on Trading Bots (`ACE` 14.0%), and fail Memory Revision. |
| **Mem0** / **A-MEM** / **MemOS** / **MemoryOS** / **ByteRover** (`2604.01599`) / **MemGuide** (`2505.20231`) | 2025–2026 | General long-term structured/hierarchical/intent-filtered memory | Unconditional top-k retrieval + lossy/append-biased updates still degrade `INEP-KNOW` Revision and `CROSSEP-KNOW` Easy. |
