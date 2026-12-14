# TraceGate Experiment Log

> **Integrity Rule (ARIS)**: Never record estimated, simulated, or placeholder numbers as real benchmark results. Every figure below traces directly to saved raw JSON logs executed in the sandbox against real `unittest` and `git` repositories.

## M0 — Deterministic Core & Harness Verification (CPU-only, $0)

- **Date**: 2026-12-13 (v0.3 core) / 2026-12-14 (M2/M3/M4 harness + analyzer)
- **Command**: `python3 -m unittest discover -s tests -v`
- **Result**: **Ran 10 tests in 0.171s — OK** (6 core M0 tests covering v0.2 sibling-file non-collision and v0.3 error-class-shifting revocation + 4 M2/M3/M4 harness tests covering 6-arm 2×2 routing & token parity, 4 drift policies, M4 longitudinal revocation CLI dry-run, and statistical analyzer math/LaTeX).

## M1 — Controlled Executable Repo Benchmark (`deepseek-v4.1-flash`, `N = 24`, 96 runs/iteration)

| Iteration | Protocol / Fix | `B0_stateless` | `B1_rag_blind` | `A1_TG_NoDrift` | `TraceGate_full` | Key Audit / Scientific Finding |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **M1-v1** | Initial (`max_tokens=1200`, isolated store) | 15/24 (62.5%) | 20/24 (83.3%, 2 harms) | 20/24 (83.3%, 1 harm) | 21/24 (87.5%, 0 harms, $p=0.0312$ vs B0) | Layer-1 Audit (`WARN`) caught `max_tokens=1200` reasoning truncation + pool asymmetry. |
| **M1-v2** | De-confounded (`max_tokens=4096`, shared 24-record store), v0.1 | 20/24 (83.3%) | 23/24 (95.8%, 1 harm) | 20/24 (83.3%, 2 harms) | 21/24 (87.5%, 1 harm) | Exposed v0.1 directory-scope sibling-file collision bug (4/8 distractor FPs, 2/8 fresh collisions). |
| **M1-v3** | **TraceGate v0.2** (witness-file anchoring), shared store, `max_tokens=4096` | **19/24 (79.2%)** | **23/24 (95.8%, 0 harms)** | **24/24 (100.0%)** | **24/24 (100.0%, 0 harms)** | Gate routing 24/24 (0% distractor FP, 0 wasted tokens). Fresh: 8/8 vs B0 4/8; overall vs B0: McNemar 5–0 ($p=0.0625$). |

## M1.5 — Multi-File Drifted Tool-Use Loop (C2) & Live Sequential Revocation (C3) (`deepseek-v4.1-flash`)

### M1.5-A: Multi-File Drifted Repos (`N = 8`, 3-step tool budget: `READ` / `PATCH`)
- `B0_binary_delete`: **8/8 (100%)** | mean steps: **2.75** | mean reads: **1.62** | mean prompt tokens: **1153.1**
- `B1_blind_replay`: **8/8 (100%)** | mean steps: **2.62** | mean reads: **1.50** | mean prompt tokens: **1497.6**
- `TraceGate_drifted`: **7/8 (87.5%)** | mean steps: **2.62** | mean reads: **1.38** (lowest reads) | mean prompt tokens: **1479.4**
- **Honest Finding (Layer 2 Audit: `CONTRADICTED` on C2b)**: `TraceGate_drifted` reduced mean file reads (`1.38` vs `1.62`), but dropped to 7/8 (`87.5%`) while spending `+326.3` more prompt tokens than `B0_binary_delete`. Harder non-ceiling multi-file repos in M3 are required to test whether C2b holds or must be downgraded/cut.

### M1.5-B: Live Multi-Episode Sequential Revocation (`4` poisoned spans × `4` sequential episodes)
- **Before v0.3 Fix** (exact `error_class` persistence check):
  - `NoRevoke_k_inf`: `mean = 4.0` injections/span, `revoked = 0/4`
  - `TraceGate_k2` (v0.2): `mean = 2.5`, `revoked = 3/4` — **caught real failure mode** on `c2_01_auth_policy`: poisoned patch masked `KeyError` into `AssertionError`, bypassing exact-class persistence!
- **After v0.3 Fix** (`store.py`: any non-zero post-edit failure of `cmd_family` disconfirms):
  - `NoRevoke_k_inf`: `mean = 4.0`, `max = 4`, `revoked = 0/4`
  - `TraceGate_k2` (v0.3): **`mean = 2.0`, `max = 2`, `revoked = 4/4`** (strictly bounded at `<= 2` failures per stale span; false-positive eviction rate on valid spans pending M4).

## M2 / M3 / M4 — MemDev-Bench Stratified Evaluation & Ablations (Harness Ready; Pending Local Execution)
- **Status**: `HARNESS_READY_PENDING_LOCAL_EXECUTION`
- **Implemented & Verified (2026-12-14)**: `tracegate/baselines.py`, `scripts/run_m2_m3_m4_harness.py`, `scripts/analyze_m2_results.py`, `tests/test_m2_harness.py`, `LOCAL_M2_RUNBOOK.md`, `PAPER_PLAN.md`, `RESEARCH_CONTRACT.md`.
- **Next Step**: Execute `LOCAL_M2_RUNBOOK.md` locally (RTX 5060 Ollama or OpenAI-compatible API + checked-out MemDev-Bench repos) and push raw `results/m2_*.json` & `results/m3_*.json` back to `aris/obelisk-tracegate` for Layer 2 re-audit and `/paper-write`.
