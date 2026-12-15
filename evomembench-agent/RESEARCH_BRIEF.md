# Research Brief: `LexiSQL vs. DenseRAG` — Deconfounding Relational State Hygiene from Retrieval Backends

`[ARIS effort: balanced | assurance: draft]`
- **Target Venue**: ICLR / NeurIPS / EMNLP / ACL (Empirical & Systems Discovery — Agent Memory)
- **Benchmarks**: **DreamBench-SWE** (`arXiv:2608.20664`, `v2.1`) + **EvoMemBench** (`arXiv:2605.18421v3`, NeurIPS 2026 E&D)
- **Compute & Budget Constraints**: Solo researcher, API + CPU sandbox only (100% training-free, zero GPU training, local Python `sqlite3` + FTS5 and optional lightweight CPU embeddings for controlled comparison).

## 1. Problem & Motivation
- **Core Question**: Do coding and tool-use agents actually need dense vector databases or heavy property-graph RAG, or is **relational state hygiene** (active-set superseding, hard scope filtering, and read-time abstention) the first-order driver of agent memory performance?
- **Why Existing Approaches Fall Short**:
  - Recent 2026 memory systems (`APEX-MEM`, `BELIEFMEM`, `SuperLocalMemory`, `SIx Harness`, `Mem0`) vary schema, revision policy, abstention, and retrieval backend simultaneously—making it impossible to tell whether gains come from dense embeddings or state hygiene.
  - On **DreamBench-SWE v2.1**, `DF-hybrid` (`83/180`, `46.11%`) fails to separate from deterministic verbatim retrieval `B5` (`82/180`, `45.56%`; V2 `p=0.518`), with `RepeatedErrorRate` `57.1%`, `IrrelevantImportRate` `47.4%`, `StaleUseRate` `20.0%`, and `OverscopeRate` `16.7%`.
  - On **EvoMemBench**, all 10 baselines drop below No-Memory on `INEP-KNOW` revision (`65.0%` $\rightarrow$ best `54.0%`), all 15 degrade `CROSSEP-KNOW Easy` (`52.1%` $\rightarrow$ best `50.0%`), and `ACE` collapses on `CROSSEP-EXEC` Trading Bots (`54.0%` $\rightarrow$ `14.0%`).

## 2. Starting Assets
- **DreamBench-SWE**: `https://arxiv.org/abs/2608.20664` | `https://github.com/iroiro147/dreambench-swe` (`v2.1.0`, `$0.036–$0.040`/successful task).
- **EvoMemBench**: `https://arxiv.org/abs/2605.18421` | `https://github.com/DSAIL-Memory/EvoMemBench` (`utilize()` / `update()` plugin interface).
- **Primary Closest Prior Art**: `APEX-MEM` (`arXiv:2604.14362`, ACL 2026 Mains), `BELIEFMEM` (Findings of EMNLP 2026), `MemTier` (`arXiv:2605.03675v3`), `SuperLocalMemory` (`arXiv:2603.02240`), `SEDM` (`arXiv:2509.09498v4`), `RSCB-MC` (`arXiv:2604.27283v1`), `SIx Harness` (`arXiv:2609.05510`).
