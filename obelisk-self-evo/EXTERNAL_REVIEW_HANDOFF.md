# External Cross-Family Reviewer Handoff Packet v2 (`assurance: submission`)

> **Why this file exists**: Per ARIS `assurance: submission` rules, automated cold-context audits in Gemini Web were executed by independent same-family Gemini subagents (`review_independence: "same-family"`, `acceptance_status: "provisional"`). To upgrade **TraceGate v2** from `provisional` to true cross-family `accepted` before committing API/Jetson budget to the v2 closing runs (Gates 1–3) or drafting LaTeX, paste the prompt below verbatim into an independent model family (e.g., Claude Opus / GPT-5 / DeepSeek R1) and bring its response back for adjudication.

## Paste-Ready Cold-Context External Review Prompt (TraceGate v2)

```
You are a skeptical Senior Area Chair for ICSE / FSE / NeurIPS / ICLR evaluating a repositioned v2 research proposal and acceptance contract after initial benchmark experiments. Do NOT flatter or hedge.

=== SCOPE LIMITS ===
Report anything genuinely flawed. Do not propose speculative wrappers, hash/digest over-defense, or corner-case obsessions. Say plainly when something is solid.

=== PROPOSAL & EMPIRICAL STATUS (TraceGate v2) ===
Working Title: TraceGate — Cross-Session Code-Drift Graceful Degradation & Episode-Level Self-Revocation

1. Problem Anchor:
When coding agents reuse cross-session procedural memory on evolving repositories, code drift creates a binary dilemma:
- Blind replay of stale recovery spans (`rag_span` / `no_check`) misleads agents into editing against obsolete code structure (pooled Jetson M2 `high_relevance_drifted`: 38.24% resolve rate across DeepSeek + Qwen, below the 41.18% stateless baseline).
- Within-session state-alignment systems such as MemTrace (arXiv:2610.04838, Oct 2026) treat bound-file edits as binary invalidation (`binary_delete`), discarding still-valid diagnostic probes, file localization clues, and verification commands.

2. Explicitly Retired v1 Claims (cut after Layer 1 & Layer 2 audit):
- Cut Same-Repo Distractor Poisoning Prevention (refuted on `qwen3.8-flash`: same-repo distractors boosted `rag_prose` to 67.65% and `cross_session_scroll` to 70.59% vs 55.88% stateless).
- Cut Step Savings over Prose Summaries (refuted on both models under 4-step cap: 3.83 vs 3.71 on DeepSeek; 3.55 vs 3.47 on Qwen).

3. Core v2 Mechanism (zero-LLM gating middleware over append-only execution logs + Git):
- Deterministic Lazy Scope + Git-Diff Gate (0 gating LLM calls): triggers only on a failing command matching `{error_class, cmd_family, target_scope}` with witness-file intersection; checks `git diff --name-only <provenance_commit>..HEAD` against `witness_files`.
- Graceful Degradation (`PASS_DRIFTED`): if any witness file drifted, deterministically strip `net_edit_diff`, retain `trigger`, `diagnostic_probes`, `verification_cmd`, and drifted file list, and prepend a `Read-Before-Patch` guard.
- Episode-Level Final-Outcome Self-Revocation (v0.4): replaces v0.3's first-post-edit-error rule (which had 13.33% FP eviction on valid records whose episodes resolved after normal iterative debugging). A record logs 1 disconfirmation iff `had_edit == True AND resolved == False` at episode end; revoked locally after `k = 2` distinct disconfirming episodes. Unedited stalls (`had_edit == False`) are excluded from hard revocation because penalizing stalls caused a 53.3% FP cliff on hard/truncated tasks.

4. Current Audited Empirical Evidence & Known Confounds (Jetson M2/M3/M4, SWE-bench Verified N=102):
- Gate 0 forensics passed (0 gating bugs: 68/68 high-relevance triggers, 0/34 distractor triggers, max hydrated tokens = 472 <= 600).
- On M2 `high_relevance_drifted`, TraceGate ranked #1 on both models: DeepSeek 38.24% (13/34) and Qwen 70.59% (24/34); pooled 54.41% (37/68) vs `rag_span` 38.24% (26/68), exact two-sided McNemar p = 0.0127 (note: pooling across models is treated as exploratory only, not primary p-value).
- On M3 drift policy ablation (DeepSeek only), `edit_stripping` scored 43.33% (0 LLM calls) vs `binary_delete` 31.67%, `no_check` 35.0%, `llm_judge` 40.0% (30 LLM calls) overall; however, on the M3 drifted slice alone, `edit_stripping` vs `binary_delete` was 9/30 vs 8/30 (p = 1.0), confounded by 20.6%-30.4% DeepSeek truncation at `max_tokens=6144` and +-20pp single-seed fresh-control variance.
- Additional confounds: 89.1% Django repo skew (114/128) and SWE-bench Verified retirement (Feb 2026).

5. Competitive Positioning (2026):
- MemTrace (arXiv:2610.04838): within-session binary invalidation (leaves cross-session to Future Work). TraceGate v2 claims cross-session graceful degradation (`edit_stripping`) + episode-level self-revocation.
- RSCB-MC (arXiv:2604.27283): risk-sensitive abstention (bandit/trained); TraceGate is training-free, zero-LLM deterministic degradation.
- StateWise (arXiv:2610.05241): repairs runtime operational state before actions, orthogonal to cross-session procedural trace reuse.
- NeurIPS 2026 ("Useful Memories Become Faulty", openreview:vagovELSsT): motivates raw verifiable spans + non-LLM gating over LLM prose consolidation.

6. Pre-Registered v2 Closing Runs & Kill-Gates (before drafting LaTeX):
- Gate 1 (M3-v2): Zero-truncation `qwen3.8-flash` (`agent_steps=6`, 0% truncation in M2) on 3-seed `high_relevance_drifted` (`N = 34 x 3 = 102` paired runs) or SWE-EVO (46 Python tasks). `edit_stripping` must beat `binary_delete` (p < 0.05, per-model exact McNemar) or cut step/token cost at matched resolution; otherwise pivot to an empirical/diagnostic paper.
- Gate 2 (M4-v2): Live `episode_end` revocation on `qwen3.8-flash` (`agent_steps=6`, N>=30 stale + N>=30 valid) achieving `max_stale_injections <= 3` AND `FP_valid <= 10%`; otherwise report the credit-assignment frontier as an empirical finding.
- Gate 3 (M2-v2, for main-track venue): 4 arms (`stateless`, `cross_session_scroll`, `binary_invalidation`, `tracegate_v2`) x SWE-EVO (46 tasks) x 2 non-truncating models (368 runs), reporting per-model exact McNemar p-values, truncated_runs, Harm Rate, and Rescue Rate.

=== YOUR TASK ===
1. Rate 1-10 on Novelty (relative to MemTrace 2610.04838), Soundness, Clarity, Significance, and Feasibility.
2. Identify the single strongest 200-word rejection argument a hostile ICSE/FSE/NeurIPS reviewer would write against TraceGate v2 even if Gates 1-2 pass.
3. Evaluate whether the Gate 1-3 kill-gates are rigorous enough—state specifically if any confound, missing baseline, or statistical flaw remains unaddressed.
4. Verdict: READY_FOR_V2_CLOSING_RUNS or BLOCKED (and if blocked, the exact minimal fix).
```
