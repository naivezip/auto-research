# SQLite / Relational Schema Memory (RAG-less Agent Memory) & Dual-Benchmark Survey

> **Scope**: Evaluating **SQLite / relational-schema-first agent memory** (AI writes/queries typed SQL tables instead of vector RAG) across **DreamBench-SWE (`arXiv:2608.20664`)** and **EvoMemBench (`arXiv:2605.18421v3`, NeurIPS 2026)**.

## 1. Benchmark Pair: Why DreamBench-SWE + EvoMemBench Is a Strong Combination

| Dimension | **DreamBench-SWE** (`arXiv:2608.20664`, Aug 2026) | **EvoMemBench** (`arXiv:2605.18421v3`, NeurIPS 2026) |
| :--- | :--- | :--- |
| **Repo / Release** | `github.com/iroiro147/dreambench-swe` (`v2.0.5`, `v2.1.0`) | `github.com/DSAIL-Memory/EvoMemBench` |
| **Core Focus** | Multi-session SWE **memory hygiene** (S1/S2 -> S3 hidden executable oracles, CSPRNG token preservation) | Unified 4-axis self-evolving memory (`INEP-KNOW`, `INEP-EXEC`, `CROSSEP-KNOW`, `CROSSEP-TOOL/WEB/EMB`) |
| **Key Taxonomy / Splits** | `C1–C10` (`C2` retrieval precision, `C3` staleness/supersession, `C4` update propagation, `C5` scope discipline, `C6` contradiction/provenance, `C7` cross-session synthesis, `C8` procedural/source-of-truth; `C9/C10` B0-headroom caveats) | 6 datasets; exposes universal **Memory Revision** drop (`INEP-KNOW`), **Compression arg loss** (`INEP-EXEC`), **Easy-task regression** (`CROSSEP-KNOW`), and **Domain negative transfer** (`CROSSEP-EXEC`) |
| **Published Baselines** | `B0` No-Mem (`0.1167`), `B5` Verbatim Event (`0.4556`–`0.494`), `DF-Hybrid` (`0.4611`–`0.528`), `B5-MEM0-LIT` (`0.5389`); null separation between `DF-Hybrid` and `B5` (`p=0.518`) | 15 systems (`BM25`, `Qwen3-Emb-4B`, `GraphRAG`, `MemAgent`, `MemoBrain`, `Mem0`, `A-MEM`, `MemOS`, `MemoryOS`, `AWM`, `SkillWeaver`, `AgentKB`, `ACE`, `ReasoningBank`, `MemEvolve`) on `DeepSeek-V3.2` |
| **Why Pair Them?** | Tests **verbatim exactness, staleness, scope, and executable SWE code contracts** | Tests **generalization across knowledge/execution, context scaling (16K–128K), and abstention on Easy tasks** |

## 2. Prior Art in "SQLite / Relational DB Instead of Vector RAG" for Agent Memory

| System / Paper | Venue / Date | Schema & Query Mechanism | Where It Stops / Your Exact Gap |
| :--- | :--- | :--- | :--- |
| **ChatDB** (Hu et al.) | arXiv 2023 | LLM generates SQL `INSERT`/`SELECT`/`UPDATE` over symbolic DB tables | Toy synthetic reasoning; no multi-session SWE hygiene, no abstention gate, no conflict provenance |
| **APEX-MEM** (`arXiv:2604.14362`) | **ACL 2026 Mains** | Property-graph ontology in SQLite (`events`, `facts`, `evidence`, `entities`, `properties`, `turns`) + read-only `GRAPHSQL` (`SELECT`/`WITH`) + `SEARCH` hybrid vector/lexical tool | **Still relies on LLM ontology extraction + hybrid vector `SEARCH`**; evaluated only on conversational QA (`LoCoMo` 88.88%, `LongMemEval` 86.2%), **not** SWE execution (`DreamBench-SWE`) or `EvoMemBench` |
| **Oracle Agent Memory** (`arXiv:2607.13157`) | arXiv Jul 2026 | Relational + JSON + vector HNSW in enterprise DB (`user/agent/thread` exact-match scoping) | Still vector-centric (`top-K=200` HNSW); conversational QA (`LongMemEval` 93.8%) |
| **PROJECTMEM** (`arXiv:2606.12329v2`) | arXiv Jun/Sep 2026 | Append-only typed plain-text event log + deterministic file-level pre-edit governance via MCP (no vector DB) | Plain-text grep/projection, **no relational SQL querying**; not evaluated on `DreamBench-SWE` or `EvoMemBench` |
| **beads** (`gastownhall/beads`) | OSS 2026 | Dolt-backed structured issue & project-memory graph (`supersedes` links) | Issue-tracking infra only; no benchmarked agent-memory evaluation |
| **Obelisk** (`tommy0103/obelisk`) | OSS 2026 | Local SQLite + FTS5 session log + agent-written JS query scripts + approved markdown cache | Engineering skill only; no formal memory-hygiene/abstention semantics or benchmark paper |

## 3. Critical Insight: Why Naive "AI Writes & Queries SQLite" Fails — And How to Make It Publishable

If you simply replace vector RAG with "LLM generates SQL `SELECT` over SQLite tables", reviewers will immediately attack two well-known failure modes:
1. **Schema Rigidity / Vocabulary Mismatch**: Free-form tasks (`CROSSEP-KNOW` / `CROSSEP-WEB`) do not match exact string equality (`WHERE key = '...'`), causing zero-recall failures unless backed by typed canonical keys + FTS5 / normalized slot schemas.
2. **Same Blind Compliance & Unconditional Injection**: Even if SQLite returns exact rows, `The Compliance Trap` (`2607.10608`) and `EvoMemBench` (`Easy` / `128K`) show that injecting stale, wrong-scope, or redundant rows still hurts accuracy.

### Winning Framing: **Schema-First Relational Memory (`SQLMem`) without Vector Embeddings**
Combine **Obelisk's SQLite raw-evidence invariant** with **Validity-Scoped, Context-Residual Gating**:
1. **Zero-Vector Relational Schema (Typed Tables + FTS5)**:
   - `episodes(ep_id, env_tag, context_hash, raw_trace, outcome)` (immutable raw evidence — satisfies DreamBench-SWE's raw-preservation invariant).
   - `state_slots(scope_key, entity, slot, value_exact, version, status ['active'|'superseded'], source_ep, confidence)` (lossless exact values for CSPRNG tokens, tool args, and `INEP-KNOW` revision).
   - `procedural_rules(rule_id, affordance_sig, precondition_json, rule_text, pass_count, fail_count)` (scoped by tool/env affordances, not brittle app names).
2. **Deterministic + Safe-SQL Read Path (`utilize()`)**:
   - **No embedding model needed**: Agent issues bounded, read-only SQLite queries (`SELECT`/`WITH` + `FTS5`, similar to `APEX-MEM`'s `S_sql` whitelist) OR deterministic slot lookups over `active` rows matching current `affordance_sig`.
   - **Active-Context Dominance & Residual Abstention**: If the active context window already covers `scope_key` or contradicts a stale row, the gate overrides/abstains (`Easy` / `128K` zero-regression).
3. **Dual-Benchmark Validation**:
   - **DreamBench-SWE** (`v2.0.5`/`v2.1.0`): Prove that zero-vector SQLite slot versioning + raw evidence beats `B5` verbatim (`0.494`) and matches/beats `B5-MEM0-LIT` (`0.5389`) on `C3` staleness, `C5` scope discipline, and exact-token preservation, **at lower cost and zero vector-DB infra**.
   - **EvoMemBench** (`INEP-KNOW` Revision, `CROSSEP-KNOW` Easy/Hard, `CROSSEP-EXEC` Trading Bots + ALFWorld): Prove the exact same SQLite schema generalizes beyond SWE to general agent memory without hurting Easy tasks.
