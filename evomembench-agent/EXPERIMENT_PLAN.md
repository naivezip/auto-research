# Experiment Plan: `LexiSQL vs. DenseRAG`

`[ARIS effort: balanced | assurance: draft]`
- **Evaluation Type**: `real_gt` (executable hidden repository oracles on DreamBench-SWE `v2.1`; official EvoMemBench `utilize()`/`update()` evaluators; M0 uses deterministic SQLite fixtures labeled `synthetic_proxy`).
- **Compute Budget**: CPU sandbox + LLM API only (Minimal Killer Pilot: ~$10 API, 1–2 days).

## 1. Claim Map

| Claim ID | Exact Claim to Put in Paper | Required Evidence | Experiment Block |
| :--- | :--- | :--- | :--- |
| **C1** | Relational state hygiene (`Hygiene-Off` $\rightarrow$ `Hygiene-On`) produces a larger performance gain than switching retrieval backend (`FTS5` $\rightarrow$ `HybridDense`) on SWE memory hygiene and knowledge revision. | Controlled 2-factor comparison on DreamBench-SWE `v2.1` + EvoMemBench `INEP-KNOW` revision with all 4 failure rates (`RepeatedErrorRate`, `IrrelevantImportRate`, `StaleUseRate`, `OverscopeRate`). | Pilot + M2 + M3 |
| **C2** | The shared relational hygiene harness avoids EvoMemBench's three universal failures: non-degradation vs. No-Memory on `INEP-KNOW` revision (`65.0%`), `CROSSEP-KNOW Easy` (`52.1%`), and `CROSSEP-EXEC Trading Bots` (`54.0%`), while exceeding `B5` (`45.56%`) on DreamBench-SWE. | Head-to-head comparison against `B0`, `Full-Context Oracle`, `B5`, `B5-MEM0-LIT`, `APEX-MEM (Full & GraphSQL-only)`, and `SuperLocalMemory`. | M1 + M2 |
| **C3** | Pre-compiled `SQLite+FTS5` templates map a clear accuracy-vs-token Pareto frontier, reducing tool calls and tokens/query by an order of magnitude vs. free-form `GRAPHSQL` while isolating the exact paraphrase regime (`CROSSEP-KNOW Hard`) where dense embeddings help. | Pareto curves (Accuracy vs. Tokens/Query & Tool Calls) across 4 backends (`Exact SQL`, `FTS5`, `FTS5+Alias`, `HybridDense`) + template vs. free-form `SELECT` ablation. | M2 + M3 |

## 2. Minimal Killer Pilot (First Run — 40-Task Stratified Slice)
Before scaling to full benchmarks, execute a pre-registered **40-task pilot** across **5 controlled arms**:
- **Slice Composition**:
  - **20 DreamBench-SWE `v2.1` tasks**: stratified across S1/S2 rule injection, fact superseding (`C3`/`C4`), scope discipline (`C5`), and multi-session synthesis (`C7`).
  - **20 EvoMemBench tasks**: `5` `INEP-KNOW` revision, `5` `CROSSEP-KNOW Easy`, `5` `CROSSEP-KNOW Hard`, `5` `CROSSEP-EXEC` (including Trading Bots).
- **5 Controlled Arms**:
  1. `No-Memory` (mandatory floor anchor)
  2. `FTS5 (Hygiene-Off)` (active-set superseding & scope filter disabled)
  3. `FTS5 (Hygiene-On)` (zero-vector SQLite + FTS5)
  4. `FTS5 + Alias Expansion (Hygiene-On)` (single-call query-time alias expansion)
  5. `HybridDense (Hygiene-On)` (identical SQLite active/scope filter + local CPU embeddings)

### Pre-Registered Go / Kill Gate
- **GO**: (a) At least one `Hygiene-On` arm beats `B5` (`45.56%`) on the DreamBench-SWE slice and avoids degradation below `No-Memory` on EvoMemBench `INEP-KNOW` revision and `CROSSEP-KNOW Easy`; **and** (b) either `Hygiene-Off -> Hygiene-On` yields a larger gain than `FTS5 -> HybridDense` on SWE/EXEC, or a sharp regime crossover emerges where zero-vector SQLite sits on the accuracy–token Pareto frontier for SWE/revision while `HybridDense` wins mainly on `CROSSEP-KNOW Hard`.
- **KILL / PIVOT**: If `HybridDense` dominates `FTS5` and `FTS5+Alias` across *both* benchmarks with negligible token overhead, drop the zero-vector angle. If *none* of the `Hygiene-On` arms clear `No-Memory` on EvoMemBench revision/Easy or `~45%` on DreamBench-SWE, fix write-time revision and abstention in the shared harness before scaling up.

## 3. Full Run Order (Post-Pilot)
1. **M0 Sanity**: Deterministic `unittest` suite verifying `state_slots_fts` alias resolution, `supersedes_id` chains, `anti_pattern` admission, and `Abstain` triggers.
2. **M1 External Baselines**: `B0`, `Full-Context Oracle`, `B5`, `B5-MEM0-LIT`, `APEX-MEM (Full & GraphSQL-only)`, `SuperLocalMemory`.
3. **M2 Main 4-Backend Sweep**: `Exact SQL`, `FTS5`, `FTS5+Alias`, `HybridDense` under identical relational hygiene.
4. **M3 Component Ablations**: `w/o Context-Residual Gate`, `w/o Write-Time Slot Resolution`, `w/o scope_* hard filters`, `Free-form SELECT vs. Compiled Templates` (reporting Easy vs. Hard accuracy, SQL error rate, and 4 DreamBench-SWE failure rates).
