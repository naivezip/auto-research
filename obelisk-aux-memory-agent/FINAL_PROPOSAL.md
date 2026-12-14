# Final Proposal: `Lazy-Scout` — Signposted Mid-Session Pull via a Harness-Bounded Auxiliary Memory Agent

`[ARIS effort: balanced | assurance: draft]`
- **Target Venue**: ICSE / FSE / NeurIPS (Autonomous Coding Agents & Agent Memory)
- **Branch**: `aris/obelisk-aux-memory-agent`
- **Status**: Proposal v1 (all 4 blocking flaws from cold-context Round-1 review resolved)

## 1. Problem Anchor & Repositioned Research Questions
Coding agents working across sessions on mutable repositories face a three-way trade-off:
- **Turn-0 Push** (`AGENTS.md`, `Obelisk-Fold`): Pays context tokens upfront on every session—even clean tasks where history is irrelevant—and must guess what matters from an often underspecified opening prompt.
- **Un-signposted Pull** (pure MCP/tool memory): Avoids Turn-0 bloat, but suffers from *unknown unknowns*—confident frontier coding agents rarely invoke optional memory tools before stepping on hidden repo traps.
- **Unconstrained Auxiliary Agents**: Multi-step ReAct loops over raw logs explode latency, cost, and stale-fact hallucination.

Building on `naivezip/obelisk` (append-only SQLite FTS5 execution trajectories + live Git DAG) and reusing the deterministic AST/diff verification infrastructure of sibling `Obelisk-Fold`, `Lazy-Scout` investigates **two falsifiable questions**:
- **Q1 (Signposted Pull vs. Push & Pure Pull)**: Does a zero-LLM deterministic `<100-token` Turn-0 *Awareness Index* paired with an on-demand, harness-bounded 3-step Auxiliary Memory Agent (`ask_project_memory`) outperform both Turn-0 Push (`Obelisk-Fold`) and Pure Pull on **end-to-end cost** (including extra main-agent turns) and **first-attempt failure prevention** across a 50/50 mixed clean/hazard task distribution?
- **Q2 (Mutable-Codebase Memory Polarity — `Anti-Pattern Guard`)**: Under matched `<=400-token` budgets and polarity-matched signposts, do negative counterfactual failure boundaries (`Negative-Only`) outperform `Positive-Only` and `Anchored-Mixed` curation—testing whether mutable-repo staleness reverses the NeurIPS 2026 tool-use polarity result (`arXiv:2611.33612`)?

---

## 2. System Architecture (`Lazy-Scout`)

### Stage 0: Zero-LLM Deterministic Polarity-Matched Signpost Index (`<=100 tokens`)
Executed synchronously at session start with **0 LLM calls** (`<50 ms`):
1. Query `~/.obelisk/obelisk.sqlite` restricted strictly to `repo_id` and **Git DAG causal ancestors of `HEAD`** (`git merge-base --is-ancestor event_commit HEAD`).
2. Keep only events whose `anchor_paths` still exist in the live working tree at `HEAD`.
3. **Polarity-Matched Filtering** (prevents rigging the Q2 polarity ablation; identical `<=100-token` / top-5 cluster cap across all arms):
   - `Negative-Only (Anti-Pattern Guard)`: `[HAZARD]` clusters (non-zero command exits, stderr traps, reverted commits).
   - `Positive-Only`: `[PATTERN]` clusters (verified passing commands / successful edit anchors on live `HEAD` paths).
   - `Anchored-Mixed`: top-5 combined clusters ranked by recency and anchor salience.
4. Render compact 1-line-per-cluster signposts (e.g., `[HAZARD] src/auth/token.py (3 prior failures: jwt/clock-skew)`). If 0 clusters survive, inject `0 tokens`.

### Stage 1: Neutral On-Demand Pull Tool & Proactive/Reactive Stratification
- The tool `ask_project_memory(question, touched_paths, recent_error?)` is **always registered** across all pull arms (never conditionally hidden) with one neutral, identical system-prompt sentence:
  > *"You have `ask_project_memory`; call it when a Turn-0 signpost matches a file or command you plan to touch, or if you hit an unexpected error."*
- **Mandatory Telemetry Stratification** (prevents `Lazy-Scout` from disguising `TraceGate`-style reactive debugging as Turn-0 prevention):
  - Every invocation is logged as **`proactive`** (`recent_error is None`, prior to any non-zero exit on the current subtask) or **`reactive`** (`recent_error is not None`, after a failure).
  - Headline metrics report **first-attempt failure prevention** (`proactive` only) separately from **post-error recovery** (`reactive`).

### Stage 2: Harness-Bounded 3-Step Auxiliary Memory Agent
Runs on a small/fast model tier (Flash / Haiku / 8B–14B class), receiving `{question, touched_paths, recent_error?, live_git_status}`:
- **Typed Read-Only Tool Surface** (Git-DAG causal filter enforced inside tool wrappers):
  1. `obelisk_search(query, path_prefix?, event_types?, limit=8)` — returns compact causal headers.
  2. `obelisk_read_span(event_id, max_chars=1200)` — fetches bounded raw content and records `event_id` in the harness's `observed_ids` ledger.
  3. `repo_peek_symbols(path)` — returns live Python/TS AST symbol outline.
  4. `emit_cards(cards)` — terminates and hands candidate tuples to Stage 3.
  5. `abstain(reason)` — terminates with empty output when history is irrelevant or superseded.
- **Hard 3-Step Finite State Machine**:
  - Step 1: Orient & issue up to 3 parallel read-only calls (or immediately `abstain`/`emit_cards`).
  - Step 2: Cross-check temporal overrides / missing spans.
  - Step 3: Tool mask **locked** to `{emit_cards, abstain}` only (guaranteed termination).
- **Output Tuple Schema** (informed by `CoReMem` anchor valuation + `Compaction Cliff` verbatim constraints):
  ```json
  {
    "polarity": "negative | positive",
    "anchor_path": "src/auth/token.py",
    "anchor_symbol": "verify_jwt_claims",
    "executable_check": "pytest tests/test_auth.py -k clock_skew",
    "note": "Actionable verbatim constraint or verified pattern (<= 35 words)."
  }
  ```
  *(Plus required `evidence_event_id` for mechanical provenance.)*

### Stage 3: Shared Mechanical Repo-Oracle Gate + Diff-Conditioned Ghost Tagging
Before any card reaches the main coding agent, the deterministic harness enforces 6 checks (reusing `Obelisk-Fold`'s verification spine):
1. **Observed Provenance**: `evidence_event_id in observed_ids` (blocks hallucinated citations).
2. **Live Path & AST Symbol Existence**: `anchor_path` exists on disk; `anchor_symbol` exists in live AST definitions.
3. **Diff-Conditioned Ghost-Warning Tagging** (replaces brittle passing-event signature matching):
   - Failing hunk/symbol was **modified or deleted** in a later causal commit **and** a subsequent causal run on that path passed $\rightarrow$ **drop** as `FIXED_IN_CODE`.
   - Failing hunk/symbol is **unchanged** at `HEAD`, even if a later causal run passed (developer worked around an external/caller trap) $\rightarrow$ **keep**, tagged `[TRAP — prior workaround passed]`.
   - Failing hunk/symbol is **unchanged** and never passed $\rightarrow$ **keep**, tagged `[ACTIVE_HAZARD]`.
4. **Polarity Policy Filter**: Enforces strict arm purity (`negative_only` drops positive cards; `positive_only` drops negative cards).
5. **Anti-Overview Filter**: Rejects generic repo descriptions.
6. **Hard Response Cap**: `<= 400 tokens` returned to the main agent (or explicit abstain message).

---

## 3. Complexity & Cost Budget
- **Turn-0 Overhead**: `0` LLM calls, `<50 ms`, `<=100 tokens` (or `0 tokens` when no causal clusters exist).
- **Per-Invocation Overhead**: `<=3` small-model calls (`<=3.5 s`) + 1 main-agent tool round-trip. Must be strictly amortized by avoiding failed edits/exploration turns on hazard-bearing tasks while paying zero aux calls on clean tasks.
- **Explicit Failure Modes Monitored**:
  1. Main-agent tool under-triggering (`<15%` proactive call rate on hazard-bearing tasks).
  2. Main-agent extra-turn USD cost exceeding `Obelisk-Fold`'s 800-token Turn-0 push cost.
  3. Semantic drift where a symbol body is unchanged but an external config/dependency invalidated the warning.
