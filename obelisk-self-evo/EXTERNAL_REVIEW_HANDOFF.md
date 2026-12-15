# External Cross-Family Reviewer Handoff Packet (`assurance: submission`)

> **Why this file exists**: Per ARIS `assurance: submission` rules, all automated cold-context audits in this Gemini Web run were executed by independent same-family Gemini subagents (`review_independence: "same-family"`, `acceptance_status: "provisional"`). To upgrade this proposal from `provisional` to true cross-family `accepted` before committing API budget to M2 experiments, paste the prompt below verbatim into an independent model family (e.g., Claude Opus / GPT-5 / DeepSeek R1) and bring its response back for adjudication.

## Paste-Ready Cold-Context External Review Prompt

```
You are a skeptical Senior Area Chair for NeurIPS / ICLR evaluating a research proposal before experiments begin. Do NOT flatter or hedge.

=== SCOPE LIMITS ===
Report anything genuinely flawed. Do not propose speculative wrappers, hash/digest over-defense, or corner-case obsessions. Say plainly when something is solid.

=== PROPOSAL SUMMARY ===
Title: TraceGate — Drift-Resilient Procedural Span Reuse via Structured Applicability Predicates
Core Problem: Coding-agent memory systems (Mem0, A-Mem, Claude-Mem, ACE, Evo-Harness) compress past trajectories into detached prose summaries and retrieve via semantic similarity. MemDev-Bench (arXiv:2610.27524) shows this causes (1) blind reuse regressions on solvable tasks and (2) loss of step-saving process information. Scroll (arXiv:2608.21690) uses programmatic CodeAct access over lossless logs, but only intra-session.

Core Insight (Procedural Drift): Cross-session coding recovery trajectories couple state-bound edit hunks (brittle under code drift) with diagnostic probes & failure invariants (durable across refactors).

Mechanism (Framework-agnostic over Append-Only Execution Log + Workspace State Inspector; reference implementation on Obelisk SQLite + CodeAct):
1. Rule-based 3-field structured applicability predicate `{error_class, cmd_family, target_scope}` extracted only when `C_fail` turns green (`exit_code==0`), self-verified (`PASS`) on provenance session before admission; strict `PASS / ABSTAIN` at $O(1)$ query time (zero LLM at write & query time). `witness_files = (error-stack files ∩ net non-reverted diff files)`.
2. Net-Recovery Span (<=600 tokens): `trigger` (<=150t) + `diagnostic_probes` (last m=3 read-only commands on witness_files/target_scope before winning edit, <=150t) + `net_edit_diff` (<=250t) + `verification_cmd`. On `git diff` drift of `witness_files`, deterministically strip `net_edit_diff` and hydrate only `trigger + diagnostic_probes + verification_cmd` (zero-LLM representation degradation vs binary content-anchoring deletion or LLM diff judge in arXiv:2609.25130).
3. Auxiliary local revocation: if first post-edit re-run of `cmd_family` within a reuse episode still fails with identical `error_class`, log 1 disconfirmation (max 1/episode); revoke after k=2 distinct episodes.

Planned Eval: M1 40-task MemDev-Bench calibration pilot (checks trigger rate >=20% on high-relevance & natural witness_files drift rate) -> M2 120-150 stratified MemDev-Bench tasks (High-Relevance Fresh, High-Relevance Drifted, Distractor). Fixed Lazy-trigger 2x2 matrix (RAG vs Structured Predicate x Prose Summary vs Net-Recovery Span) + Stateless + Cross-Session Scroll + 1D ablations (Ambient vs Lazy; Binary Delete vs LLM Diff Judge 2609.25130 vs Edit-Stripping; Strict vs +FTS5 Fallback). Metrics: Resolved, Rescue, Harm, Reuse Coverage, Mean Steps, Input Tokens, Coverage-Harm Pareto Frontier.

=== YOUR TASK ===
1. Rate 1-10 on Novelty, Soundness, Clarity, Significance, Feasibility.
2. Identify the single strongest 150-word rejection argument a hostile NeurIPS/ICLR reviewer would write against this proposal.
3. State whether this proposal is READY_FOR_M1_PILOT or BLOCKED (and if blocked, the exact minimal fix).

```
