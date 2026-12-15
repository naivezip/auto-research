# Novelty Check: `LexiSQL vs. DenseRAG` (Relational State Hygiene vs. Retrieval Backends)

`[ARIS effort: balanced | assurance: draft]`
- **Overall Novelty Verdict**: **Original v0 (`SQLMem` naive SQLite+FTS5) = `BORDERLINE REJECT / INCREMENTAL`** $\rightarrow$ **Repositioned v2 (`LexiSQL vs. DenseRAG` Deconfounding Study) = `STRONG ACCEPT / LOCKED`**
- **Reviewer Provenance**: Two fresh cold-context independent subagent rounds (`review_independence: "same-family"`, `acceptance_status: "provisional"`).

## 1. Atomic Claims Audited Against 2026 Prior Art
- **C1 (Deconfounding State Hygiene vs. Backend)**: Isolating relational active-set revision + hard scope filtering + read-time abstention (`Hygiene-Off` vs `Hygiene-On`) while sweeping lexical (`SQLite+FTS5`, `FTS5+Alias`) vs. `HybridDense` backends on DreamBench-SWE and EvoMemBench.
- **C2 (First-Order vs. Second-Order Effect)**: Demonstrating that state hygiene drives a larger gain than switching from zero-vector FTS5 to dense embeddings on SWE hygiene and knowledge revision, while mapping the exact paraphrase regime (`CROSSEP-KNOW Hard`) where dense retrieval remains necessary.
- **C3 (Pareto Efficiency over `APEX-MEM`)**: Showing that pre-compiled parameterized SQLite+FTS5 templates avoid `APEX-MEM`'s `3.3x` `GRAPHSQL` schema-discovery overhead and `81,604` tok/query cost while remaining competitive on accuracy.

## 2. Closest Prior Work Delta Matrix

| Prior Work | Overlap | Exact Technical Delta |
| :--- | :--- | :--- |
| **APEX-MEM** (ACL 2026) | SQLite append-only store + read-only `SELECT` | Evaluates only conversational QA; `GraphSQL-only` drops `-7.55` pts due to free-form schema discovery (`3.3x` calls). We use pre-compiled templates, isolate state hygiene vs. backend, and test SWE + continual evolution. |
| **BELIEFMEM** (EMNLP 2026 Findings) | Immutable episodes + active-set revision chains | Conversational QA only; uses dense retrieval + LLM per-round resolver without decoupling retrieval backend or testing SWE scope hygiene. |
| **MemTier** (`arXiv:2605.03675v3`) | Lexical BM25 vs. dense tradeoff | Shows BM25 score dominance in linear blends; we replace linear blending with hard SQL relational predicates before FTS5 ranking and test agentic SWE/tool execution. |
| **SuperLocalMemory** (`arXiv:2603.02240`) | Local SQLite + FTS5 | Focuses on OWASP ASI06 poisoning defense and LTR latency; lacks active-set slot superseding, abstention gating, and SWE/EvoMemBench evaluation. |
| **SEDM** / **RSCB-MC** / **SIx Harness** | Selective / precision-gated injection | Either require learned gates/bandits or are `N=1` operational studies; none hold relational hygiene constant across zero-vector vs. dense retrieval backends. |

## 3. Killer Attacks Resolved Before Implementation
1. **Easy-Task Compliance Paradox**: Fixed by separating deterministic SQL scope/status filtering (Step A) from query-side lexical specificity / uncertainty abstention (Step B), preventing unnecessary injection on parametric `CROSSEP-KNOW Easy` questions.
2. **FTS5 Vocabulary Mismatch**: Addressed without ideology via single-call query-time multi-alias expansion (`FTS5+Alias`) and an explicit `+HybridDense` arm on the exact same schema.
3. **Write-Time `slot_key` Drift & Rule Poisoning**: Resolved via write-time `state_slots_fts` key canonicalization before `supersedes_id` linking, and outcome-verified admission for `procedural_rules` (`verified_rule` vs. `anti_pattern`).
4. **Template Expressivity**: 4 pre-compiled parameterized templates cover routine lookups; 1-hop bounded read-only `SELECT` fallback handles compositional/temporal queries.
