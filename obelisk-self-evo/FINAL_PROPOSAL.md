# Final Proposal: TraceGate — Drift-Resilient Procedural Span Reuse via Structured Applicability Predicates

`[ARIS effort: max | assurance: submission | status: READY_FOR_EXPERIMENT_PLAN (provisional, same-family)]`
- **Target Venue**: NeurIPS / ICLR 2027 (ML Systems / Agentic SWE Track)
- **Reference Implementation Substrate**: `naivezip/obelisk` (SQLite + FTS5 trajectory log & CodeAct `query(code)` / `attune(code)`)
- **Review Trajectory**: Round 1 (`PROPOSAL_v0`: Novelty 5 / Soundness 4 → `MAJOR_REVISION_NEEDED`) → Round 2 (`PROPOSAL_v1`: Novelty 7 / Soundness 7 / Clarity 8 / Feasibility 8 → `MINOR_REVISIONS_THEN_READY`) → **Final Locked Specification (`v1.1`)**.

---

## 1. Frozen Problem Anchor & Unified Scientific Thesis

When coding agents operate across sequential tasks in evolving repositories, existing training-free memory systems (Mem0, A-Mem, Claude-Mem, ACE, Evo-Harness) compress past sessions into detached prose summaries and retrieve them via semantic similarity. *MemDev-Bench* (`arXiv:2610.27524`) exposes two coupled failure modes of this paradigm: (1) agents reuse retrieved memories without reassessing applicability against current repository state, causing regressions on otherwise solvable tasks; and (2) compressed memories omit step-level process details that actually save steps compared to raw historical trajectories. Meanwhile, *Scroll* (`arXiv:2608.21690`) proves programmatic access over lossless event logs beats compression, but operates strictly **intra-session**.

**Core Insight (The Procedural Drift Problem)**: Unlike declarative repository facts (*Impact Is Not Invalidation*, `arXiv:2609.25130`) or single-session logs (*Scroll*), cross-session coding recovery trajectories couple two components with **opposite drift lifetimes**:
- **State-bound edit hunks** (brittle: silently induce regressions when target files or APIs drift), and
- **Diagnostic probes & failure invariants** (durable: remain valid across code refactors).

**Framework-Agnostic Abstraction**: TraceGate requires only two generic primitives — an **Append-Only Execution Log** (tool calls, failures, file history) and a **Workspace State Inspector** (`git diff`, file paths, stderr). `naivezip/obelisk` serves as the Section 4 reference implementation (`query(code)` for read-only predicate evaluation and span hydration; `attune(code)` for auditable `remember()`/`forget()`).

**Three Core Claims**:
- **C1 (Zero-LLM Structured Applicability Predicates)**: Deterministic 3-field structural predicates (`{error_class, cmd_family, target_scope}`) extracted purely by deterministic log parsers (zero LLM calls at both write-time and query-time) and self-verified (`PASS`) on their provenance session provide $O(1)$, default-safe (`PASS / ABSTAIN`) gating that drastically cuts harmful-memory regressions without sacrificing useful reuse coverage.
- **C2 (Net-Recovery Span Slicing & Drift-Induced Representation Degradation)**: Extracting only the scoped net-recovery chain (bounded at 600 tokens) preserves raw-trajectory step savings without interleaved exploration noise; when `witness_files` have structurally drifted, **deterministically stripping `net_edit_diff` while retaining `diagnostic_probes + verification_cmd`** outperforms both binary content-anchoring deletion (`2609.25130`) and ungated raw injection.
- **C3 (Bounded-Mistake Local Revocation — Auxiliary)**: Without offline Docker/CI validation splits (`ZhuLong-SE`, `EvoSkillQA`), checking error persistence on the **first re-run of `cmd_family` after at least one workspace edit within a reuse episode** (capped at 1 disconfirmation per episode) and revoking via `forget()` after $k=2$ distinct episodes guarantees at most 2 local failures per stale span with zero LLM reflection cost.

---

## 2. Minimal Locked Mechanism Specification

### 2.1 Deterministic Structured Predicate Extraction & Admission
1. **Trigger Condition**: A candidate record is extracted at session end **only if** a failing command `C_fail` (`exit_code != 0`) later succeeds (`exit_code == 0`) on the **identical normalized `cmd_family`** within the same session.
2. **Rule-Based 3-Field Predicate** (zero LLM calls at write-time and query-time):
   ```json
   {
     "error_class": "normalized_exception_or_linter_code",
     "cmd_family": "normalized_test_or_build_command",
     "target_scope": "module_or_file_path_prefix",
     "provenance_session_id": "sess_...",
     "witness_files": ["src/module/file.py"]
   }
   ```
   - `witness_files` is strictly defined as `(files referenced in error stack/stderr) ∩ (net non-reverted diff files between t_fail and t_pass)` (falling back to `target_scope`-filtered net diff files when stack traces omit paths), eliminating unrelated interleaved edits.
3. **Admission Self-Check**: Execute the compiled SQL/JS predicate once against the provenance session's pre-recovery state; admit via `attune(remember())` **only if it evaluates to `PASS`**.
4. **Query-Time Gating**: Evaluated deterministically in $O(1)$ on lazy triggers (tool/test failure or touching a historically failure-prone file). Primary method enforces strict `PASS / ABSTAIN` (default-safe silence). FTS5 fallback is excluded from the primary method and evaluated only as a separate 1D ablation.

### 2.2 Net-Recovery Span Slicing & Drift-Induced Representation Degradation
When a predicate returns `PASS`, the runtime hydrates a **Net-Recovery Span** capped at **600 tokens** (matched to prose-summary budget):
1. `trigger` ($\le 150$ tokens): failing command + concise normalized error trace.
2. `diagnostic_probes` ($\le 150$ tokens): the **most recent $m=3$ read-only inspection commands** in `[t_fail : t_pass]` targeting `witness_files` or `target_scope` prior to the winning edit (excluding generic `ls`/`grep` exploration noise).
3. `net_edit_diff` ($\le 250$ tokens): net non-reverted diff between `t_fail` and `t_pass` restricted strictly to `witness_files`.
4. `verification_cmd` ($\le 50$ tokens): the identical `cmd_family` confirming `exit_code == 0`.

**Zero-LLM Drift Degradation Policy**: Before injection, inspect `git diff --name-status` / `fileHistory` on `witness_files` since `provenance_session_id`:
- **Fresh (`witness_files` unchanged)**: Hydrate full 4-slot Net-Recovery Span.
- **Drifted (`witness_files` modified or renamed)**: **Deterministically strip `net_edit_diff`** and hydrate only `trigger + diagnostic_probes + verification_cmd` with an explicit structural drift tag (`[DRIFTED_WITNESS: EDIT_OMITTED]`).

### 2.3 Bounded-Mistake Local Revocation (Auxiliary)
- Within any **reuse episode** where a span was injected for `(error_class = E, cmd_family = C)`, wait until the agent performs **at least one workspace edit** and then executes the **first re-run of `C`**.
- If that first post-edit re-run still fails with identical `error_class = E`, record **1 disconfirmation** for that episode (strictly capped at 1 per episode to avoid penalizing intra-session retries).
- After **$k = 2$ distinct episodes** with disconfirmations, deterministically invoke `attune(forget(id))`.

---

## 3. Positioning vs. 2026 Closest Prior Work
- **vs. `MemDev-Bench` (`2610.27524`)**: Benchmark/diagnosis only; TraceGate directly operationalizes its two prescriptions (preserve process information + reassess applicability against current repo state).
- **vs. `Scroll` (`2608.21690`)**: Intra-session programmatic log management; TraceGate solves **inter-session procedural drift** via structured gating + edit-stripping degradation (explicitly compared against `Cross-Session Scroll`).
- **vs. `Impact Is Not Invalidation` (`2609.25130`)**: Studies declarative repo facts with LLM diff judges (`Pr[c false | c, d]`); TraceGate operates on **procedural recovery spans** via zero-LLM representation degradation (explicitly compared against both binary content-anchoring deletion and `2609.25130` LLM diff judge).
- **vs. `AMV-Guard` (`2610.31446`)**: Learned counterfactual/VOI 3-way gate over declarative memory graphs; TraceGate is strictly training-free, $O(1)$ query-time deterministic, and tailored to coding execution logs.
- **vs. `ZhuLong-SE` (`2611.26912`) & `EvoSkillQA` (`2612.13341`)**: Rely on offline held-out validation splits / Docker replay; TraceGate operates online without offline splits via bounded-mistake local revocation.
