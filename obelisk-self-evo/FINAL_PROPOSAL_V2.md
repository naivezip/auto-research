# Final Proposal v2: TraceGate — Cross-Session Code-Drift Graceful Degradation & Episode-Level Self-Revocation

`[ARIS effort: max | assurance: submission | status: REFINED_FROM_M2_M3_M4_DATA]`

## 1. Problem Anchor
Coding agents that retain cross-session procedural memory face a specific, high-impact failure mode as repositories evolve: **code drift**. When files touched by a prior fix are modified in subsequent commits, blindly re-injecting the historical patch (`cell_1_2_rag_span` / `no_check`) misleads the agent into editing against obsolete code structure (`38.24%` pooled resolve rate across DeepSeek + Qwen, *below* the `41.18%` stateless baseline). Conversely, within-session state-consistency systems such as MemTrace (`arXiv:2610.04838`, Oct 2026) treat bound-file modification as **binary invalidation** (`binary_delete`), discarding the entire trace and throwing away still-valid diagnostic probes, file/module localization clues, and verification commands.

## 2. Repositioned Thesis & Core Mechanism
TraceGate v2 is a zero-LLM, deterministic lifecycle middleware for cross-session coding-agent memory built around three tight mechanisms:

1. **Deterministic Scope + Git-Diff Drift Gate (0 Gating LLM Calls)**:
   - Triggers lazily only on an actual failing command (`error_class`, `cmd_family`, `target_scope` witness intersection).
   - Computes `git diff --name-only <provenance_commit>..HEAD` against the record's `witness_files`.
   - If `drifted_files` is empty -> `PASS_FRESH` (inject full `<=600`-token recovery span).
   - If `drifted_files` is non-empty -> `PASS_DRIFTED` (**Graceful Degradation**).
2. **Drift-Induced Edit-Stripping + Read-Before-Patch Guard (`PASS_DRIFTED`)**:
   - Deterministically strips `net_edit_diff` (preventing stale patch copy-paste).
   - Retains `trigger`, `diagnostic_probes`, `verification_cmd`, and explicit list of drifted files.
   - Prepends an explicit `ACTION REQUIRED` guard instructing the agent to inspect current file contents before emitting any patch.
   - **Empirical signal (Jetson M2 + M3)**: Ranked **#1 on `high_relevance_drifted` across both model families** (`38.24%` DeepSeek, `70.59%` Qwen; pooled `54.41%` vs ungated span `38.24%`, exact two-sided McNemar `p = 0.0127`), and outperformed `binary_delete` (`31.67%`), `no_check` (`35.0%`), and `llm_judge` (`40.0%`, 30 LLM calls) in M3 (`43.33%`, 0 LLM calls).
3. **Episode-Level Final-Outcome Self-Revocation (v0.4)**:
   - Replaces v0.3's first-post-edit-error rule (which suffered `13.33%` false-positive eviction on valid records whose episodes later resolved after normal iterative debugging) with **episode-level settlement**:
     - A record accumulates a disconfirmation iff `had_edit == True AND resolved == False` at episode end.
     - After `k = 2` distinct disconfirming episodes, the record is locally deactivated (`active = 0`).
     - Intermediate edit failures in episodes that ultimately resolve (`resolved == True`) do **not** penalize the record (`0.0%` FP on recorded M4 trace).
     - Unedited stalls (`had_edit == False`) are explicitly excluded from hard revocation because penalizing all unresolved episodes causes a `53.3%` false-positive cliff on hard/truncated tasks.

## 3. Empirical Insights Surfaced by Jetson M2/M3/M4 (Preserved Honestly)
- **Same-repo distractors are not poison; drifted high-relevance patches are**: On `qwen3.8-flash`, same-repo distractor injection boosted `cell_1_1_rag_prose` (`67.65%`) and `cross_session_scroll` (`70.59%`) above stateless (`55.88%`), whereas drifted ungated spans dropped *below* stateless (`50.0%` vs `52.94%`).
- **Truncation & single-seed noise confound**: `deepseek-v4.1-flash` truncated on `21–31/102` tasks per arm even at `max_tokens=6144`, producing 3–6 task swings on identical prompts; `qwen3.8-flash` had `0` truncations and is therefore the primary clean backbone for multi-seed drifted validation.
- **Step-saving claim (C2a) retired**: Under a 4-step loop cap, structured spans do not reduce mean step counts relative to prose summaries.

## 4. Minimal Closing Experiment Plan (Jetson v2)
1. **Block V2-A (Qwen 3-Seed Drifted Validation — Highest Priority)**: Run `qwen3.8-flash` (0 truncations) on `high_relevance_drifted` (`N = 34 x 3 seeds = 102` paired runs) across `{cell_0_stateless, cell_1_2_rag_span, cell_2_2_tracegate, m3_drift_binary_delete, cross_session_scroll}` to lock statistically significant (`p < 0.01`) separation over both stateless and binary deletion with explicit mean +/- std error bars.
2. **Block V2-B (M4-v2 Live Episode-Level Revocation)**: Re-run `m4_longitudinal` with `--revocation-mode episode_end` on `qwen3.8-flash` (`agent_steps=6`, 0 truncations) so edits actually fire on stale spans and verify both low `max_stale_injections` and `~0%` FP eviction rate.
3. **Block V2-C (Optional External Validity — SWE-EVO)**: Run the 46 pure-Python release-evolution tasks of SWE-EVO (`arXiv:2512.18470`) to preempt reviewer concerns about SWE-bench Verified retirement.
