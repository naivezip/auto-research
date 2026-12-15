# Research Idea Candidates & Cold-Context Review

> **Review Provenance**: `review_independence: "same-family"` | `acceptance_status: "provisional"` (cold-context Gemini subagent reviewer, 2026-12-15). For true cross-family sign-off before major engineering commitment, re-run the critique prompt on an external model family.

## 1. Candidate Scorecard (Cold-Context Reviewer)

| Candidate | Core Mechanism | Novelty (1–5) | Scoop Risk | Publishability (1–5) | Feasibility (1–5) | Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **A: Symbol-Graph + AST Rebase** | Tree-sitter/LSP scope inference + AST-diff incremental rebase | 2 | High | 2 | 3 | **Reject** (mashup of Co-Coder/ATM/STORM/Claim Plane; blind to non-AST conflicts in STALE) |
| **B: Failure-Memory + Zero-LLM Gate** | Cross-wave failure coupling memory + TraceGate drift interception | 3 | Med | 3 | 4 | **Partial Keep** (cut cross-wave memory; keep zero-LLM tool-boundary gate) |
| **C: Contract-Stub-First + 2×2 Study** | Freeze `.pyi`/`.d.ts` stubs upfront + 2×2 Timing×Specificity ablation | 2 | High | 3 | 5 | **Partial Keep** (cut rigid upfront stubs; keep 2×2 scientific spine) |
| **D: NP-Bench-Real + Hybrid Agent** | New real-repo dynamic-drift benchmark + hybrid coordinator | 2 | High | 2 | 2 | **Reject** (5 parallel-agent benchmarks already dropped in 2026; solo budget cannot out-scale) |

## 2. Recommended Synthesized Path (Highest Publishability)

### Working Concept: **Tool-Boundary Just-in-Time Contract Gating** (`TraceGate` × `NP-Bench` 2×2 Spine)
- **Target Venue**: FSE / ASE 2027 (primary) or ACL / ICML 2027.
- **Core Thesis**: Three 2026 findings sit in unresolved tension—upfront prose specs fail (`CooperBench`), fail-closed runtime locks abort and waste budget (`Claim Plane`), and passive peer messages go unacted upon (`ParallACT`), yet exact post-hoc peer diffs recover 82%–93% of semantic failures (`STALE`). The real bottleneck is **delivery timing + actionable representation at the tool boundary**, not LLM planning intelligence.
- **What to Stitch**:
  1. **Zero-LLM Tool-Boundary Contract Gate (reuse `Obelisk/TraceGate`)**: Instead of aborting fail-closed (`Claim Plane`) or sending passive inbox messages (`ParallACT`), intercept the agent's exact `read` / `edit` / `test` tool boundary when it touches a coupled surface, and inject the peer's **minimal exact diff / executable contract check** inline in the tool response.
  2. **2×2 Scientific Spine (`Timing` × `Specificity`)**: Resolve `NP-Bench`'s acknowledged `C1-DETECT` vs `C1-PLAN` confound and `STALE`'s untested online-message gap on existing real-repo benchmarks (`STALE` + `Claim Plane`'s 30 frozen `CooperBench` pairs + `NP-Bench`).
- **What to Cut**:
  - Cut cross-wave failure memory (empty on wave 1 of single-shot benchmarks; custom multi-wave benchmark looks self-serving).
  - Cut rigid upfront stub-freezing (overlaps `CodeTeam`; brittle on dynamic untyped Python invariants in Django/SymPy/xarray/seaborn).
  - Cut building a brand-new benchmark from scratch (use `STALE` + `CooperBench` 30-pair slice + `NP-Bench`).

## 3. Minimal Killer Pilot (Run Before Committing Months)

- **Evaluation Slice**: 25 clean-merge semantic conflict tasks from `STALE` (where oracle post-hoc message recovers 93%) + 10 pairs from `Claim Plane`'s 30 frozen `CooperBench` pairs. Single frontier model, `K=1` initially.
- **5 Pilot Arms**:
  1. `C0`: No coordination baseline.
  2. `Pre-flight + Prose`: `CooperBench`-style shared plan upfront.
  3. `Mid-flight + Vague`: `NP-Bench C1-DETECT`-style reactive warning.
  4. `Mid-flight + Exact Diff (Passive)`: Broadcast minimal peer diff to agent inbox upon peer write (isolates `ParallACT` read/act failure).
  5. `Mid-flight + Exact Diff (Trace-Gated)`: `Obelisk/TraceGate` intercepts at the exact tool boundary (`read`/`edit`/`test` on coupled target) and injects minimal exact diff / contract check inline without aborting.
- **Go / No-Go Gate**:
  - **GO**: Arm 5 recovers `>= 50%` of the `C0 -> Oracle` gap on `STALE` AND beats both Arm 2 (`Pre-flight Prose`) and Arm 4 (`Passive Exact Diff`) by `>= 15` percentage points without `Claim Plane`'s fail-closed abort overhead.
  - **KILL / PIVOT**:
    - If Arm 4 ≈ Arm 5: tool-boundary gating adds no value over simple diff broadcasting -> kill TraceGate angle.
    - If Arm 5 ≈ `C0` on `STALE`: peers' breaking edits happen too late during parallel execution for mid-flight diffs to exist in time -> pivot to **post-write targeted semantic repair** instead of mid-flight gating.
