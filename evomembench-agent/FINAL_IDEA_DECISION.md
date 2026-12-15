# Final Idea Decision: LexiSQL vs. DenseRAG (Deconfounding Relational State Hygiene from Retrieval Backends)

> **ARIS Decision**: `[ARIS effort: balanced | assurance: draft]` | **Locked Winner**: **Idea 4 (`LexiSQL vs. DenseRAG`) + Minimal Relational Hygiene Control**  
> **Review Provenance**: `review_independence: "same-family"` | `acceptance_status: "provisional"` (Cold-Context Area Chair Subagent)

---

## 1. Area Chair Scorecard Across Candidate Ideas

| Idea | Novelty vs. 2026 Prior Art | Defensibility Against Rejections | Feasibility (Solo + API/CPU) | Top-Venue Fit | AC Decision |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **1. SQLMem-Contract** (4-part architecture mashup) | 2 | 2 | 3 | 2 | Reject |
| **2. TraceSQL** (execution-synchronized slots) | 3 | 2 | 3 | 2 | Reject |
| **3. AbstainSQL** (training-free abstention rule) | 3 | 2 | 3 | 3 | Weak Reject |
| **4. LexiSQL vs. DenseRAG** (controlled Pareto & hygiene-vs-backend study) | **4** | **4** | **4** | **4** | **Accept (Lock In)** |

### Why Ideas 1–3 Were Rejected
- **Idea 1 (`SQLMem-Contract`)**: Recombines BELIEFMEM active-set slots + SuperLocalMemory SQLite+FTS5 + `WHERE` filtering + SIx/SEDM abstention, creating an unmanageable ablation burden.
- **Idea 2 (`TraceSQL`)**: Execution signals cannot supersede *non-inferable* human rules injected in DreamBench-SWE S1/S2, and restricting EvoMemBench to `EXEC` cherry-picks away `KNOW` revision and Easy-degradation failures.
- **Idea 3 (`AbstainSQL`)**: Abstention is crowded (SEDM, RSCB-MC, SIx Harness), a training-free heuristic cannot guarantee monotonic non-degradation without hurting non-inferable recall, and read-time abstention is orthogonal to SQLite.

---

## 2. Locked Idea Specification

- **Working Title**: *Do Coding and Tool Agents Need Vector Databases? Deconfounding Relational State Hygiene from Retrieval Backends*
- **One-Sentence Thesis**: Holding relational active-set revision, scope filtering, and read-time abstention constant across DreamBench-SWE and EvoMemBench, we show that **state hygiene—not dense vector indexing—drives the majority of agent memory gains**, mapping the exact accuracy-vs-token Pareto boundary where zero-vector `SQLite+FTS5` matches or outperforms hybrid dense RAG and where dense retrieval remains necessary.

### Why This Beats the Alternatives
1. **Deconfounds 2026 Literature**: `APEX-MEM` (`arXiv:2604.14362`), `BELIEFMEM` (EMNLP 2026 Findings), `SuperLocalMemory` (`arXiv:2603.02240`), `PROJECTMEM` (`arXiv:2606.12329v2`), and `Mem0` vary schema, revision, abstention, and retrieval backend simultaneously. Holding state hygiene constant isolates the true causal effect of each layer.
2. **Immune to Negative-Result Risk**: Publishable under *either* empirical outcome—if zero-vector `SQLite+FTS5` dominates/matches `HybridDense` on the accuracy–token–latency Pareto frontier, it is a strong systems-simplification result; if `HybridDense` wins strictly on cross-episode paraphrases (`CROSSEP-KNOW Hard`) while tying/losing on SWE and revision, it yields a crisp regime-boundary recipe.
3. **Neutralizes Its Own Kill Argument**: Benchmarking the shared relational control against published SOTA (`B5-MEM0-LIT` `53.89%` on DreamBench-SWE v2.1; beating No-Memory on EvoMemBench `INEP-KNOW` revision `65.0%` and `CROSSEP-KNOW` Easy `52.1%`) + a **Hygiene-Off vs. Hygiene-On** control proves *relational state hygiene is first-order while vector vs. lexical retrieval is second-order outside paraphrase regimes*.

---

## 3. Minimal Killer Pilot (1–2 Days, CPU + ~$10 API)

Build one lean (~600 LOC) Python `sqlite3` + FTS5 harness (`episodes`+FTS5, `state_slots` with `status`/`scope`/`supersedes_id`, `procedural_rules`, plus a simple lexical-overlap/scope abstention gate) and evaluate on a **40-task stratified slice**:
- **20 tasks from DreamBench-SWE v2.1** (stratified across S1/S2 rule injection, fact superseding, and multi-session recall).
- **20 tasks from EvoMemBench** (`5` `INEP-KNOW` revision, `5` `CROSSEP-KNOW` Easy, `5` `CROSSEP-KNOW` Hard, `5` `CROSSEP-EXEC` including Trading Bots).

### 5 Controlled Arms
1. `No-Memory` (mandatory floor anchor)
2. `FTS5 (Hygiene-Off)` (active-set superseding & scope filter disabled — isolates state hygiene vs. backend)
3. `FTS5 (Hygiene-On)` (zero-vector SQLite + FTS5)
4. `FTS5 + Alias Expansion (Hygiene-On)` (lightweight query/slot alias expansion)
5. `HybridDense (Hygiene-On)` (identical SQLite active/scope filter + local CPU embeddings)

### Pre-Registered Go / Kill Gate
- **GO**: (a) At least one `Hygiene-On` arm beats `B5` (`45.56%`) on the DreamBench-SWE slice and avoids degradation below `No-Memory` on EvoMemBench `INEP-KNOW` revision and `CROSSEP-KNOW` Easy; **and** (b) either `Hygiene-Off -> Hygiene-On` produces a larger gain than `FTS5 -> HybridDense` on SWE/EXEC, or a sharp regime crossover appears where zero-vector SQLite sits on the Pareto frontier for SWE/revision while `HybridDense` wins mainly on `CROSSEP-KNOW Hard`.
- **KILL / PIVOT**: If `HybridDense` dominates `FTS5` and `FTS5+Alias` across *both* benchmarks with negligible token overhead, drop the "zero-vector beats dense" framing. If *none* of the `Hygiene-On` arms clear `No-Memory` on EvoMemBench revision/Easy or ~45% on DreamBench-SWE, fix write-time revision and abstention in the shared harness before scaling up.
