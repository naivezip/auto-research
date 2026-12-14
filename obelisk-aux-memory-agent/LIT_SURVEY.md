# Deep Literature Survey: Auxiliary Memory Agents & Harness-Constrained Context Curation for Coding Agents

`[ARIS effort: balanced | assurance: draft]`
- **Date**: 2026-12-14
- **Scope**: Auxiliary memory agents/modules, proactive/anticipatory session bootstrap, value-guided curation, type-safe compaction, and repository-level context injection for coding agents over execution trajectories (`naivezip/obelisk`).

## 1. Taxonomy by Core Mechanism

### Axis A: Repository Context Files & Turn-0 Empirical Reality
1. **Evaluating AGENTS.md** (Gloaguen et al., Feb/Sep 2026, `arXiv:2602.11988`): Empirical evaluation of static repo context files (`AGENTS.md` / `CLAUDE.md`) across coding agents. Shows static context files generally do **not** improve task pass rates while increasing inference cost by **>20%** on average; generic repository overviews are unhelpful, whereas concise **non-standard practices** (unusual build/test steps) provide the main value.
2. **AGENTS.md Security & Enforcement Gap** (NeuralTrust / Forever Security / CSA study of 481 `CLAUDE.md` files, 2026): Only ~4%–16% of written rules in `CLAUDE.md` correspond to mechanically enforceable controls; treating unverified Markdown as trusted instructions creates both drift and prompt-injection/poisoning risks.

### Axis B: Proactive, Anticipatory & Sleep-Time Auxiliary Memory
3. **Sleep-time Compute: Beyond Inference Scaling at Test-time** (Lin et al., Apr 2025, `arXiv:2504.13171`): Shifts memory reasoning/pre-computation out of test-time onto available context before queries arrive. Achieves ~5x test-time compute reduction and 2.5x amortized cost across repeated queries, but is most effective when queries are predictable from context and lacks code-mutation invalidation.
4. **Librarian Agents: Anticipatory Filesystem Construction via RL** (Singh, Zhang, Lee, Nair, Kumar, Finn; COLM 2026 / OpenReview, `arXiv:2610.22273`): Trains a dedicated **builder/librarian agent** via RL (`CreateFile`, `MergeFiles`, `Delete`, `Stop`) to transform a raw document corpus into a hierarchical synthetic filesystem workspace with provenance links before downstream queries arrive (+33pp on BrowseComp-Plus, +31pp zero-shot on BRIGHT). **Critical Gap**: Assumes a **static corpus** $\mathcal{D}$; in live software repos, Git commits continuously invalidate synthetic filesystem nodes.
5. **Scaling Proactive Compute: When Agents Anticipate the Task** (`arXiv:2612.00191`, Nov 2026): Studies proactive compute allocation when agents anticipate upcoming tasks prior to explicit user prompts.
6. **Letta Code** (2025–2026): Memory-first coding agent harness with Git-versioned memory blocks (`MemFS`), `/sleeptime` periodic consolidation, lifecycle hooks, and 7 built-in subagents (`recall`, `reflection`, `history-analyzer`). **Gap**: Memory blocks are self-rewritten by the LLM without mechanical AST/Git-diff proof-checking against the live codebase.

### Axis C: What Deserves Memory? Valuation, Credit & Eviction
7. **CoReMem: Cost-Internalizing Memory for Successive Coding Tasks with Prospective Valuation** (Li et al., Yale & Tsinghua, Nov 2026, `arXiv:2611.17316`): Directly targets successive coding tasks (`ChainSWE`). Uses **prospective segment valuation** (valuing trajectory segments by what they save on the *next* task) and discovers that **memory value concentrates heavily in anchors—references to repository locations and executable checks**. Raises resolve-per-token by **+41%** on ChainSWE. **Critical Gap**: Requires on-policy RL adaptation of the 27B actor model itself; not plug-and-play for frozen frontier models via an external auxiliary AI.
8. **LAMARCK: What Deserves Memory? Behavioral Counterfactuals Make LLM-Agent Memory Self-Evolving** (ICLR 2027 submission, Nov 2026): Controlled comparison of 4 curation signals. Demonstrates two crucial negative findings: (a) **LLM introspective self-evaluation is the weakest curation signal**, and (b) **abstractive summarization destroys override structure** (`FactConsolidation 0.000–0.100`). Proposes leave-one-out behavioral credit (`Score with e - Score without e`) for poisoning immunity. **Gap**: Relies on QA probe sets rather than executable/mechanical software-repo probes.
9. **NEMORI: What Deserves Memory: Adaptive Memory Distillation** (Ma et al., Aug 2025 / Apr 2026, `arXiv:2508.03341`): Data-driven adaptive distillation based on intrinsic properties of interaction sequences.
10. **Forget to Improve: On-Device LLM-Agent Continual Learning via Budget-Curated Memory** (Wu et al., Jun 2026, `arXiv:2606.25115`): Shows net-value budget-curated eviction simultaneously lowers footprint/latency and reduces memory-injection attack success without hurting accuracy.

### Axis D: Type-Safe Compaction & Structure-Guided Folding
11. **The Compaction Cliff in Long-Running AI Agent Memory** (Zerhoudi, Mitrovic, Granitzer; CIKM 2026, `arXiv:2608.22752`): Proves that **type-blind hierarchical summarization silently drops or inverts hard Constraints (`C`)** when constraints compete for tokens with episodic logs. Hard behavioral constraints have *zero* loss tolerance and must be separated from lossy episodic summaries.
12. **MemFolder: Structure-Guided Memory Folding for Efficient Agent Memory Management** (Liu et al., Nov 2026, `arXiv:2611.26427`): Plug-and-play post-construction compression combining `RecordFolder` (anchor selection + entity-aware temporal chaining) and `ContextFolder` (Planner -> ratio-guided grammar Compressor -> Blind Verifier recovery loop). **Critical Gap**: Blind QA verification checks faithfulness to *historical text logs*, not faithfulness to the *current mutated codebase*.

### Axis E: Lightweight SLM Auxiliary Modules & Unified Memory Policies
13. **LightMem: Lightweight LLM Agent Memory with Small Language Models** (Zhang et al., ACL 2026, `arXiv:2604.07798`): Splits memory into **lightweight SLMs for high-frequency online control** (83ms retrieval, 581ms end-to-end on a single 4090) and heavier offline consolidation (+2.5 F1 over A-MEM on LoCoMo).
14. **A-MEM** (Xu et al., NeurIPS 2025, `arXiv:2502.12110`) & **MIRIX-2.0** (`arXiv:2611.12068`, Nov 2026): Dynamic Zettelkasten note linking (A-MEM) and multi-agent meta-memory orchestration (MIRIX-2.0); both highlight multi-call LLM overhead during memory maintenance.
15. **Memory as Action (MemAct)** (Zhang et al., ACL 2026 Findings, `arXiv:2510.12635`) & **CAMG-RL** (`arXiv:2609.34422`, Sep 2026): End-to-end RL unifying memory editing/filesystem ops with the main agent policy (MemAct-RL-14B cuts context length by 51%). **Gap**: Requires post-training the main agent backbone; cannot wrap frozen commercial coding agents.

---

## 2. Comparative Matrix

| Paper | Venue / Year | Core Mechanism | Key Finding / Metric | Critical Gap for Obelisk Coding Agents |
| :--- | :--- | :--- | :--- | :--- |
| Evaluating AGENTS.md | arXiv 2026 | Empirical audit of static repo context | >20% cost increase, no general pass-rate gain | Static, unverified, bloats Turn 0 |
| CoReMem | arXiv Nov 2026 | Prospective valuation + anchor credit | +41% resolve/token on ChainSWE; value = anchors | Requires RL fine-tuning of 27B actor |
| Librarian Agents | COLM 2026 | RL builder -> anticipatory filesystem | +33pp BrowseComp+, +31pp BRIGHT | Assumes static corpus; no Git invalidation |
| Compaction Cliff | CIKM 2026 | Type-aware vs. type-blind compaction | Type-blind summarization drops hard Constraints | No software-repo constraint extractor |
| MemFolder | arXiv Nov 2026 | Planner–Compressor–Blind-Verifier | Jointly cuts unit count & token length | Verifies against old logs, not live HEAD |
| LAMARCK | ICLR 2027 sub | LOO behavioral counterfactual credit | LLM self-eval weakest; abstraction breaks overrides | Needs QA probes, not code/Git probes |
| LightMem | ACL 2026 | Online SLM control + offline LLM | 83ms retrieval, 581ms E2E, +2.5 F1 vs A-MEM | Dialogue focus, not Git/AST trajectory |
| Sleep-time Compute | arXiv 2025 | Async pre-computation before query | ~5x test-time compute cut, 2.5x amortized cost | Needs query predictability; no drift gate |
| MemAct / CAMG-RL | ACL/arXiv 2026 | RL-trained unified memory policy | -51% context (MemAct); strong SWE-bench (CAMG) | Coupled to main model weights |

---

## 3. Synthesized Research Gaps (Direct Inputs to `/idea-creator`)

1. **The Living-Codebase Anticipation Gap**: `Librarian Agents` and `Sleep-time Compute` show huge gains from anticipatory memory construction, but assume static corpora. Coding repos mutate continuously; an auxiliary memory AI needs **Git-diff-driven incremental invalidation** so anticipatory views never go stale.
2. **The Frozen-Actor Anchor Gap**: `CoReMem` proves cross-session coding memory value concentrates in **repo anchors + executable checks**, but trains the actor via RL. How can an external **Harness-Bounded Auxiliary AI** deliver anchor-centric value to *frozen* frontier coding agents?
3. **The Type-Blind Summarization / Override Destruction Gap**: Both `Compaction Cliff` and `LAMARCK` prove that free-form LLM summarization silently destroys hard constraints and temporal override chains. An auxiliary memory module must enforce **type-stratified retention** (lossless constraint/override ledger vs. budgeted anchor notes).
4. **The Verification Grounding Gap**: `MemFolder` uses a blind LLM verifier against historical text, while `LAMARCK` shows LLM self-evaluation is unreliable. In software engineering, the **live repository + Git DAG + AST** is an *exact, zero-cost mechanical oracle* that can replace LLM-as-judge verification.
5. **The Push vs. Pull & Compute-Elasticity Gap**: Always pushing a Turn-0 summary risks the `AGENTS.md` +20% cost tax; always running a multi-step memory agent adds Turn-0 latency. We lack a principled architecture deciding **when to abstain, when to use a sub-second SLM module, when to escalate to a bounded micro-agent, and when to defer to on-demand pull**.
