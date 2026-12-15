# Paper Plan: TraceGate — Drift-Resilient Procedural Span Reuse via Structured Applicability Predicates

`[ARIS effort: max | assurance: submission | target_venue: NeurIPS / ICLR 2027 (ML Systems / Agentic SWE Track)]`

---

## 1. Core Thesis & Venue Positioning

- **Title (Working)**: *TraceGate: Drift-Resilient Procedural Span Reuse for Cross-Session Coding Agents via Structured Applicability Predicates*
- **Page Budget**: 9 pages main body (NeurIPS/ICLR standard) + References + Appendix.
- **Core Scientific Thesis**: Cross-session coding recovery trajectories couple two components with **opposite drift lifetimes**—brittle state-bound edit hunks and durable diagnostic probes. Training-free coding agent memory should therefore replace ungated semantic prose retrieval with (1) deterministic 3-field structured applicability predicates (`{error_class, cmd_family, target_scope}` with witness-file anchoring), (2) zero-LLM drift-induced representation degradation (stripping `net_edit_diff` while retaining `diagnostic_probes + verification_cmd`), and (3) episode-capped local revocation ($k=2$) triggered by any post-edit command failure.

---

## 2. Claims-Evidence Matrix (Strict ARIS Grounding)

| Claim | Paper Statement | Current Grounded Evidence | Pending Required Evidence (`DATA_NEEDED`) |
| :--- | :--- | :--- | :--- |
| **C1** | Deterministic 3-field structured predicates (`PASS / ABSTAIN`) with witness-file anchoring cut harmful-memory regressions while preserving reuse coverage at zero gating LLM cost. | **M1-v3 (`N=24`, `deepseek-v4.1-flash`)**: `TraceGate_full` 24/24 (100.0%, 0 harms) vs `B0_stateless` 19/24 (79.2%, McNemar 5–0, $p=0.0625$) and `B1_rag_blind` 23/24 (95.8%); 24/24 routing accuracy, 0% distractor FP. | `<!-- DATA_NEEDED: M2 main 2x2 (120-150 stratified MemDev-Bench tasks, 2 backbones, paired bootstrap 95% CI & Coverage-Harm Pareto Frontier) -->` |
| **C2a** | Net-Recovery Span slicing ($\le 600$ tokens) preserves raw-trajectory step savings compared to prose summaries at matched token budgets. | **M0 + Harness**: Deterministic token parity verified ($\le 600$ tokens across all cells). | `<!-- DATA_NEEDED: M2 row-wise comparison Cell (1,2) vs (1,1) and Cell (2,2) vs (2,1) on Mean Steps & Input Tokens -->` |
| **C2b** | On drifted `witness_files`, zero-LLM edit-stripping degradation outperforms binary content-anchoring deletion, ungated injection, and matches/beats LLM Diff Judge (`2609.25130`) at zero gating LLM cost. | **M1.5-A (`N=8`)**: Lowest mean file reads (`1.38` vs `1.62` for `B0_binary_delete` and `1.50` for `B1_blind_replay`), but `B0` hit 100% ceiling on descriptive filenames and `TraceGate_drifted` scored 7/8 due to 0-read shortcut on `c2_01_auth_policy`. | `<!-- DATA_NEEDED: M3 4-policy drift ablation on 60 stratified MemDev-Bench tasks (30 Fresh + 30 Drifted) breaking the B0 ceiling -->` |
| **C3** | Episode-capped local revocation ($k=2$ distinct episodes on any post-edit `cmd_family` failure) bounds repeat failures per stale span without offline Docker/CI splits. | **M1.5-B (`4` poisoned spans × `4` episodes, v0.3)**: `TraceGate_k2` strictly bounded at `mean=2.0, max=2, revoked=4/4` vs `NoRevoke_k_inf` `mean=4.0, max=4, revoked=0/4` (including error-class-shifting regressions). | `<!-- DATA_NEEDED: M4 longitudinal real-repo stream reporting Repeat-Failure Bound & False-Positive Eviction Rate -->` |

---

## 3. Section-by-Section Blueprint (9-Page Main Body)

1. **Abstract (0.25p)**
   - Problem: Cross-session regression & loss of procedural detail in prose-summary agent memory (`MemDev-Bench`).
   - Insight: Procedural Drift dichotomy (brittle edits vs. durable diagnostic probes).
   - Method: TraceGate (3-field predicates + witness anchoring + zero-LLM `git diff` edit-stripping + $k=2$ local revocation).
   - Headline Results: `<!-- DATA_NEEDED: M2 headline Net Gain, Harm reduction %, and M3 drift ablation numbers -->`.
2. **Introduction (1.25p)**
   - Concrete motivating failure example from `M1-v2` (sibling-file collision) and `M1.5-B` (error-class-shifting poisoned patch).
   - Figure 1: Overview diagram contrasting Prose RAG vs. Binary Deletion vs. TraceGate Drift-Degraded Span Reuse.
   - Numbered contributions tightly locked to C1, C2a/C2b, and C3.
3. **Related Work & Positioning (0.75p)**
   - Training-free agent memory (Mem0, A-Mem, ACE, Claude-Mem), intra-session execution logs (*Scroll*, `arXiv:2608.21690`), declarative repo fact invalidation (*Impact Is Not Invalidation*, `arXiv:2609.25130`), learned memory gates (*AMV-Guard*, `arXiv:2610.31446`), and offline validation splits (*ZhuLong-SE*, `arXiv:2611.26912`; *EvoSkillQA*, `arXiv:2612.13341`).
4. **Method: TraceGate (2.25p)**
   - §4.1 Framework-Agnostic Abstraction (Append-Only Execution Log + Workspace State Inspector; `naivezip/obelisk` SQLite/FTS5 reference substrate).
   - §4.2 Zero-LLM Predicate Extraction, Witness-File Anchoring (v0.2 fix), and Admission Self-Check.
   - §4.3 Net-Recovery Span Slicing ($\le 600$ tokens, $m=3$ probes) & Zero-LLM Drift Degradation (`PASS_FRESH` vs `PASS_DRIFTED`).
   - §4.4 Bounded-Mistake Local Revocation ($k=2$ distinct episodes, v0.3 any-failure post-edit rule).
   - Algorithm 1: O(1) Query-Time Gating & Drift Degradation pseudocode.
5. **Experimental Setup (1.0p)**
   - De-confounded 2×2 design under fixed Lazy timing (`Cell 0`, `1,1`, `1,2`, `2,1`, `2,2`, `Cross-Session Scroll`).
   - Stratified `MemDev-Bench` (`arXiv:2610.27524`) protocol, strict token parity ($\le 600$ tokens), statistical protocol (Wilson 95% CI, 10,000 paired bootstrap resamples, Exact McNemar).
6. **Main Results & Ablations (2.5p)**
   - §6.1 Controlled Calibration & Diagnostic Findings (M1-v1→v3 & M1.5-A/B: how ARIS audits caught truncation, sibling-file collision, and error-class-shifting bugs).
   - §6.2 Main 2×2 Results (Table 1 + Figure 2 Coverage–Harm Pareto Frontier): `<!-- DATA_NEEDED: M2 -->`.
   - §6.3 Targeted 1D Ablations (Table 2: Drift Policies, Trigger Timing, FTS5 Fallback): `<!-- DATA_NEEDED: M3 -->`.
   - §6.4 Longitudinal Revocation & Error Forensics (Figure 3 + failure taxonomy): `<!-- DATA_NEEDED: M4 -->`.
7. **Limitations, Broader Impact & Conclusion (1.0p)**
   - Explicit failure modes: silent semantic drift with untouched `witness_files`, 0-read over-reliance on drifted hints (observed on `c2_01_auth_policy`), and non-deterministic flaky test suites triggering premature eviction.

---

## 4. Planned Figures & Tables

| Asset | Type | Source Script / Tool | Status |
| :--- | :--- | :--- | :--- |
| **Figure 1**: TraceGate Procedural Drift Architecture | Illustration / SVG | `/paper-illustration` or `/figure-spec` | Ready to generate before `/paper-write` |
| **Figure 2**: Coverage–Harm Pareto Frontier | Quantitative Plot | `scripts/analyze_m2_results.py --output-fig` | Script verified; awaiting M2 JSON |
| **Table 1**: Main 2×2 De-Confounded Evaluation | LaTeX Table | `scripts/analyze_m2_results.py --output-tex` | Script verified; awaiting M2 JSON |
| **Table 2**: M3 1D Ablations (Drift / Timing / Fallback) | LaTeX Table | `scripts/analyze_m2_results.py` | Awaiting M3 JSON |
| **Table 3**: M1-v1→v3 & M1.5-B Diagnostic Progression | LaTeX Table | `results/m1_v3_statistical_analysis.json`, `results/m1_5_c2_c3_summary.json` | Data ready |

---

## 5. Gate Before `/paper-write`

Per ARIS `assurance: submission`, `/paper-write` MUST remain gated until:
1. Local M2 (`N=120-150`) and M3 (`N=60`) runs complete via `LOCAL_M2_RUNBOOK.md` and raw JSON logs are committed.
2. Layer 2 `/result-to-claim` re-audits M2/M3/M4 and upgrades C1, C2a, C2b, and C3 to `SUPPORTED` (or narrows scope honestly).
3. All citations in `FINAL_PROPOSAL.md` (`2608.21690`, `2609.25130`, `2610.27524`, `2610.31446`, `2611.26912`, `2612.13341`) pass Layer 4 `/citation-audit` against primary arXiv/DBLP metadata.
