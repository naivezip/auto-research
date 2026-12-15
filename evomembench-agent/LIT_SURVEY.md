# Literature Survey: Relational / SQLite Agent Memory, State Hygiene & Selective Gating (Dec 2026)

`[ARIS effort: balanced | assurance: draft]`

## 1. Anchor Benchmarks

| Benchmark | Venue / ID | Scope & Evaluation | Key Verified Numbers | Exposed Failure Modes |
| :--- | :--- | :--- | :--- | :--- |
| **DreamBench-SWE** | `arXiv:2608.20664` (`v2.1`, Aug 2026) | Multi-session SWE memory hygiene (S1/S2 non-inferable rules/facts; S3 hidden repo executable oracle; C1–C8). | `B0` `21/180 (11.67%)`, `B5` `82/180 (45.56%)`, `DF-hybrid` `83/180 (46.11%)`, `B5-MEM0-LIT` `97/180 (53.89%)`. V2 `DF-hybrid` vs `B5`: `p=0.518`. | `RepeatedErrorRate` `57.1%`, `IrrelevantImportRate` `47.4%`, `StaleUseRate` `20.0%`, `OverscopeRate` `16.7%`. |
| **EvoMemBench** | `arXiv:2605.18421v3` (NeurIPS 2026 E&D) | 4-axis continual agent memory (`INEP-KNOW`, `INEP-EXEC`, `CROSSEP-KNOW`, `CROSSEP-EXEC`) via unified `utilize()`/`update()`. | `INEP-KNOW FC-SH`: No-Mem `65.0%` vs best `54.0%`. `CROSSEP-KNOW Easy`: No-Mem `52.1%` vs best `50.0%`. `Trading Bots`: `ACE` `54.0%` $\rightarrow$ `14.0%`. | Universal revision degradation, Easy-task compliance trap, cross-environment negative transfer. |

## 2. Prior Art Grouped by Mechanism

| Paper | Venue / Date | Core Mechanism | Key Metric / Finding | Exact Gap vs. Our Study |
| :--- | :--- | :--- | :--- | :--- |
| **APEX-MEM** (`arXiv:2604.14362`) | ACL 2026 Mains (Amazon AGI) | SQLite 7-table property graph + append-only events + read-only `GRAPHSQL` (`SELECT`/`WITH`) + hybrid semantic `SEARCH`. | LoCoMo `88.88%` (GPT-5), LongMemEval `86.2%`. `GraphSQL-only` drops `-7.55` pts (`-11.18` open-domain) with `3.3x` calls (`27,282` vs `8,260`); mean `81,604` tok/query (`2.69M` GC tok/conv). | Conversational QA only; confounds free-form text-to-SQL discovery cost with non-vector retrieval; no SWE or EvoMemBench eval. |
| **BELIEFMEM** | Findings of EMNLP 2026 (Oct 2026) | AGM belief-base revision (`EXP`/`REV`/`DUP`/`CON` LLM resolver) + immutable episodes + active-set revision chains. | LoCoMo `92.3%`, BEAM-100K `54.5%` (contradiction resolution `56.2%` vs `1.8–3.7%`). | Conversational QA only; relies on embeddings + LLM per-round resolver; no SWE scope filtering or Easy-task abstention. |
| **MemTier** (`arXiv:2605.03675v3`) | arXiv May 2026 | Tiered memory & retrieval bottleneck analysis. | Unbounded raw BM25 overwhelms bounded recency/tier signals by `5–10x`; on knowledge-update, dense regresses `-0.125` vs BM25, while multi-session gains `+0.077` from dense/hybrid. | Analyzes linear score blending rather than hard SQL relational filtering before BM25 ranking; no SWE/EvoMemBench eval. |
| **SuperLocalMemory** (`arXiv:2603.02240`) | arXiv Feb 2026 | Local-first SQLite + FTS5 + Leiden clustering + Bayesian trust + adaptive LTR. | `10.6ms` median latency; OWASP ASI06 poisoning defense. | No `state_slots` superseding chains, no read-time abstention, no DreamBench-SWE or EvoMemBench eval. |
| **SEDM** (`arXiv:2509.09498v4`) | arXiv Oct 2026 | Write-time A/B replay admission + learned Calibrated Memory Gate (CMG). | Always-use turns 73 failures into successes but flips **32 successes into failures**; CMG saves `19–31%` input tokens. | Expensive A/B replay + learned gate; not tested on SWE hygiene or SQLite vs. dense backend isolation. |
| **RSCB-MC** (`arXiv:2604.27283v1`) | arXiv Apr 2026 | 16-feature risk-sensitive contextual bandit for read-time abstention in bug-fix retrieval. | Selective abstention avoids stale migration / wrong-venv injection. | Read-time bandit only; does not address write-time slot canonicalization or EvoMemBench continual revision. |
| **SIx Harness** (`arXiv:2609.05510`) | arXiv Aug 2026 | Operational reliability engineering over SQLite (`claude-mem` BM25+vector); *"Silence must be the default"*. | `78,933` production hooks, `N=1` case study on a 633k-LOC repo. | No controlled benchmark or ablation separating state hygiene from vector retrieval. |
| **Supersede** (`arXiv:2606.27472v1`) | arXiv Jun 2026 | GRPO RL post-training to overwrite bounded notes memory. | Trains weights to reduce stale-value persistence. | Requires GPU RL training; ours is 100% training-free external relational state. |
| **PROJECTMEM** (`arXiv:2606.12329v2`) | arXiv Jun/Sep 2026 | Append-only typed plain-text log + deterministic pre-edit MCP governance. | Zero-vector governance for coding agents. | No SQL relational querying or FTS5 retrieval. |
| **The Compliance Trap** (`arXiv:2607.10608`) & **Correlated Promotion** (`arXiv:2609.30813`) | NeurIPS 2026 / Sep 2026 | Diagnostic benchmarks for blind compliance (`17–31%` collapse) and false-belief propagation (`97–99%`). | Establishes cost of uncontested stale/false memory admission. | Diagnostic benchmarks; do not isolate SQLite+FTS5 vs. dense backends. |

## 3. Root-Cause Audit of DreamBench-SWE `DF-hybrid` Source Code
Inspecting `iroiro147/dreambench-swe/src/dream_memory/{memory_store.py,retrieval.py,contradiction_repair.py}` explains why `DF-hybrid` (`46.11%`) failed to beat `B5` (`45.56%`):
1. **Naive lexical store**: In-memory dictionary list using regex `_tokens()` set overlap—no FTS5 BM25 ranking or query-time alias expansion.
2. **Overly conservative default repair**: `default_judge` cannot canonicalize aliased slot keys across sessions, leaving `StaleUseRate` at `20.0%`.
3. **No read-time abstention**: `RetrievalTask` filters and truncates by token budget but never abstains on active-context dominance or Easy queries, leaving `IrrelevantImportRate` at `47.4%`.
