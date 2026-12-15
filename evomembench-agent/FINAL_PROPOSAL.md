# Final Proposal: `LexiSQL vs. DenseRAG` — Do Coding and Tool Agents Need Vector Databases?

`[ARIS effort: balanced | assurance: draft]`
- **Working Title**: *Do Coding and Tool Agents Need Vector Databases? Deconfounding Relational State Hygiene from Retrieval Backends*
- **Target Venue**: ICLR / NeurIPS / EMNLP (Empirical & Systems Discovery — Agent Memory)
- **Status**: Locked via Cold-Context Area Chair Review (ready for 40-task Minimal Killer Pilot)

## 1. One-Sentence Thesis
Holding relational active-set revision, scope filtering, and read-time abstention constant across **DreamBench-SWE** and **EvoMemBench**, we show that **state hygiene—not dense vector indexing—drives the majority of agent memory gains**, mapping the exact accuracy-vs-token Pareto boundary where zero-vector `SQLite+FTS5` matches or outperforms hybrid dense RAG and where dense retrieval remains necessary.

## 2. Shared Relational Hygiene Harness (~600 LOC Python `sqlite3` + FTS5)
To eliminate confounding variables across retrieval backends, all arms share one lean relational schema implementing DreamBench-SWE's core invariant (**raw episodes are never destroyed**):

```sql
-- 1. Append-only raw evidence + FTS5 BM25 index
CREATE TABLE episodes (
    episode_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id   TEXT NOT NULL,
    scope_repo   TEXT DEFAULT '',
    scope_env    TEXT DEFAULT '',
    role         TEXT NOT NULL,
    content      TEXT NOT NULL,
    created_at   TEXT NOT NULL
);

CREATE VIRTUAL TABLE episodes_fts USING fts5(
    content, scope_repo, session_id,
    content='episodes', content_rowid='episode_id',
    tokenize='porter unicode61'
);

-- 2. Versioned active-set state slots with superseding chain
CREATE TABLE state_slots (
    slot_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    slot_key          TEXT NOT NULL,
    slot_value        TEXT NOT NULL,
    status            TEXT NOT NULL CHECK(status IN ('active', 'superseded', 'retracted')),
    supersedes_id     INTEGER REFERENCES state_slots(slot_id),
    scope_repo        TEXT DEFAULT '',
    scope_env         TEXT DEFAULT '',
    source_episode_id INTEGER NOT NULL REFERENCES episodes(episode_id),
    updated_at        TEXT NOT NULL
);

CREATE VIRTUAL TABLE state_slots_fts USING fts5(
    slot_key, slot_value, scope_repo,
    content='state_slots', content_rowid='slot_id'
);

-- 3. Scope-bound, outcome-verified procedural rules
CREATE TABLE procedural_rules (
    rule_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    trigger_pattern   TEXT NOT NULL,
    instruction       TEXT NOT NULL,
    outcome_type      TEXT NOT NULL CHECK(outcome_type IN ('verified_rule', 'anti_pattern')),
    scope_repo        TEXT DEFAULT '',
    scope_env         TEXT DEFAULT '',
    scope_tool        TEXT DEFAULT '',
    status            TEXT NOT NULL CHECK(status IN ('active', 'superseded', 'disabled')),
    source_episode_id INTEGER NOT NULL REFERENCES episodes(episode_id),
    updated_at        TEXT NOT NULL
);
```

## 3. Core Mechanisms (Controlled Across All Arms)
1. **Write-Time Slot Canonicalization**: Before inserting a new `state_slots` row, query `state_slots_fts` within the same `scope_repo` to match aliased keys (e.g., `py_ver` $\rightarrow$ `python_version`), inherit the canonical `slot_key`, link `supersedes_id`, and atomically mark the old row `superseded`.
2. **Outcome-Verified Rule Admission**: `procedural_rules` are admitted as `active` `verified_rule` only upon execution/test pass or explicit user confirmation; failed trajectories are stored strictly as `anti_pattern` warnings.
3. **Filter-Before-Rank Pre-Compiled Templates**: Four parameterized queries (`get_active_slots`, `get_slot_history`, `search_episodes_fts5`, `get_scoped_rules`) enforce `status = 'active'` and `(scope_repo, scope_env)` predicates *before* BM25 or dense ranking, with a single bounded read-only `SELECT` fallback for compositional queries.
4. **Two-Stage Context-Residual Abstention Gate**:
   - **Step A (Active-Context Dominance, Zero-LLM)**: Suppress stored slots contradicted by the active prompt/file/tool output and mark them `superseded`.
   - **Step B (Parametric Necessity + Margin Gate)**: Inject retrieved evidence only when the query references private repo/session entities or exhibits low zero-memory confidence with sufficient retrieval margin; otherwise return empty (`Abstain`).

## 4. Why This Framing Is Publishable Under Either Empirical Outcome
- **Outcome A (Zero-Vector Pareto Win)**: `SQLite+FTS5 (+Alias)` matches or beats `HybridDense` across SWE and EvoMemBench at a fraction of token/infra cost $\rightarrow$ strong systems-simplification result.
- **Outcome B (Sharp Regime Crossover)**: `Hygiene-Off` $\rightarrow$ `Hygiene-On` dominates SWE/revision while `HybridDense` earns its keep strictly on cross-episode semantic paraphrase (`CROSSEP-KNOW Hard`) $\rightarrow$ crisp, actionable regime-boundary discovery.
