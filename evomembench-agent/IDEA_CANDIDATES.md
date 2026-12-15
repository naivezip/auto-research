# Idea Candidates & Cold-Context Area Chair Selection

`[ARIS effort: balanced | assurance: draft]`
- **Reviewer Provenance**: Fresh cold-context independent subagent (`review_independence: "same-family"`, `acceptance_status: "provisional"`).

## 1. Ranked Candidates (Area Chair Scorecard, 1–5)

| Rank | Idea Title | Core Mechanism | Novelty | Defensibility | Feasibility | Top-Venue Fit | AC Decision |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **Idea 4: `LexiSQL vs. DenseRAG`** | Controlled Pareto & hygiene-vs-backend study holding 3-table relational hygiene constant while sweeping 4 retrieval backends (`Exact SQL`, `FTS5`, `FTS5+Alias`, `HybridDense`). | **4** | **4** | **4** | **4** | **Accept (Lock In)** |
| 2 | Idea 3: `AbstainSQL` | Training-free parametric-residual abstention rule over SQLite+FTS5. | 3 | 2 | 3 | 3 | Weak Reject |
| 3 | Idea 2: `TraceSQL` | Deterministic execution/workspace-synchronized SQLite slot invalidation. | 3 | 2 | 3 | 2 | Reject |
| 4 | Idea 1: `SQLMem-Contract` | 4-part architecture combining Filter-Before-Rank SQLite, write-time slot resolution, compiled templates, and dual-stage abstention. | 2 | 2 | 3 | 2 | Reject |

## 2. One-Sentence Kill Arguments (Why Ideas 1–3 Were Dropped)
- **Idea 1 (`SQLMem-Contract`)**: Every component is a 2026 recombination (`BELIEFMEM` active-set slots, `SuperLocalMemory` SQLite+FTS5, `WHERE` filtering, `SIx`/`SEDM` abstention), leaving an unmanageable ablation burden.
- **Idea 2 (`TraceSQL`)**: Deterministic execution signals cannot supersede *non-inferable* human rules injected in DreamBench-SWE S1/S2, and restricting EvoMemBench to `EXEC` cherry-picks away `KNOW` revision and Easy-degradation failures.
- **Idea 3 (`AbstainSQL`)**: Abstention is crowded (`SEDM`, `RSCB-MC`, `SIx Harness`), a training-free heuristic cannot guarantee monotonic non-degradation without crushing non-inferable recall, and read-time abstention is orthogonal to SQLite.
- **Idea 4 (`LexiSQL vs. DenseRAG`) — Risk to Neutralize**: If the shared relational harness underperforms SOTA baselines or merely rediscovers classic IR wisdom (*"lexical beats dense on identifiers, loses on paraphrases"*), reviewers will dismiss it as a benchmark sweep on a weak baseline. **Neutralized** by benchmarking the shared control against published SOTA (`B5-MEM0-LIT` `53.89%`, EvoMemBench No-Memory floors) and including a `Hygiene-Off vs. Hygiene-On` control arm.
