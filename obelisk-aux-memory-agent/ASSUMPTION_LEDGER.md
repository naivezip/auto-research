# Assumption Ledger: `Lazy-Scout` M0 Spine

`[ARIS /research-implement-feature | effort: balanced]`
Declared before implementation so no hidden assumptions enter `src/lazy_scout.py`.

1. **Token Budget Approximation**: In deterministic offline/sandbox mode without a model-specific tokenizer, tokens are estimated conservatively as `max(1, len(text) // 4)` (char/4 ceiling). Live API runs should swap in exact tokenizer counts in telemetry.
2. **Obelisk SQLite Schema**: Assumes a read-only SQLite table `events` with columns `(event_id TEXT PRIMARY KEY, repo_id TEXT, branch TEXT, commit_sha TEXT, timestamp REAL, event_type TEXT, polarity TEXT, command TEXT, exit_code INTEGER, anchor_paths TEXT, anchor_symbols TEXT, summary TEXT, content TEXT)` plus optional FTS5 virtual table `events_fts` (falls back gracefully to `LIKE` if FTS5 is absent in a minimal test fixture). `anchor_paths` and `anchor_symbols` are JSON-encoded lists of strings.
3. **Git DAG Ancestry**: Determined strictly via `git merge-base --is-ancestor <event_commit> HEAD` (exit code 0 = causal ancestor). Events with unknown/unreachable commits are rejected.
4. **Signpost Cap & Purity**: Stage 0 caps signposts at `max_clusters = 5` and `max_tokens = 100`, grouping by primary `anchor_path`. `negative_only` selects only `polarity == 'negative'` (or `exit_code != 0`), `positive_only` selects only `polarity == 'positive'` (`exit_code == 0`), and `anchored_mixed` selects both ranked by recency.
5. **Bounded 3-Step FSM**: `max_steps = 3`. Steps 1–2 allow up to `3` read-only tool calls per step (`obelisk_search`, `obelisk_read_span`, `repo_peek_symbols`) or immediate termination (`emit_cards`, `abstain`). Step 3 locks allowed tools strictly to `{"emit_cards", "abstain"}`; any violation terminates with an `abstain` verdict logged as `fsm_violation`.
6. **Diff-Conditioned Ghost Tagging**:
   - Computes modified line spans on `anchor_path` via `git diff -U0 -M <event_commit>..HEAD -- <anchor_path>`.
   - If `anchor_symbol` is present in a Python file, checks whether any diff hunk overlaps the AST node's `[lineno, end_lineno]` span.
   - If no `anchor_symbol` is given (or non-Python file), treats any non-empty diff on `anchor_path` as modified.
   - For negative cards: `(modified AND later_causal_pass)` -> drop (`FIXED_IN_CODE`); `(unchanged AND later_causal_pass)` -> keep with tag `[TRAP — prior workaround passed]`; `(unchanged AND no_later_pass)` -> keep with tag `[ACTIVE_HAZARD]`; `(modified AND no_later_pass)` -> keep with tag `[DRIFTED_HAZARD]`.
   - For positive cards: `(modified)` -> drop (`DRIFTED_PATTERN`); `(unchanged)` -> keep with tag `[VERIFIED_PATTERN]`.
7. **Response Budget**: Stage 3 caps total rendered cards at `<= 400` estimated tokens, preserving order of surviving cards.
