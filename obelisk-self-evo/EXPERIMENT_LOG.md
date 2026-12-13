# TraceGate Experiment Log

> **Integrity Rule (ARIS)**: Never record estimated, simulated, or placeholder numbers as real benchmark results. Every figure below traces directly to saved raw JSON logs executed in the sandbox against real `unittest` and `git` repositories.

## M0 — Deterministic Core Verification (CPU-only, $0)

- **Date**: 2026-12-13
- **Command**: `python3 -m unittest discover -s tests -v`
- **Result**: **Ran 5 tests in 0.047s — OK**

## M1 — Controlled Executable Repo Benchmark (`deepseek-v4.1-flash`, `N = 24`, 96 runs/iteration)

| Iteration | Protocol / Fix | `B0_stateless` | `B1_rag_blind` | `A1_TG_NoDrift` | `TraceGate_full` | Key Audit / Scientific Finding |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **M1-v1** | Initial run (`max_tokens=1200`, isolated per-task store) | 15/24 (62.5%) | 20/24 (83.3%, 2 harms) | 20/24 (83.3%, 1 harm) | 21/24 (87.5%, 0 harms, $p=0.0312$ vs B0) | **Layer-1 Audit (`WARN`)** caught `max_tokens=1200` reasoning truncation in 18/20 failures + retrieval-pool asymmetry. |
| **M1-v2** | De-confounded (`max_tokens=4096`, shared 24-record store), TraceGate v0.1 | 20/24 (83.3%) | 23/24 (95.8%, 1 harm) | 20/24 (83.3%, 2 harms) | 21/24 (87.5%, 1 harm) | **Exposed real algorithmic flaw**: directory-level `target_scope` caused 4/8 distractor FPs and 2/8 fresh sibling-file collisions. |
| **M1-v3** | **TraceGate v0.2 fix** (witness-file anchoring in `gate.py`), shared 24-record store, `max_tokens=4096` | **19/24 (79.2%)** | **23/24 (95.8%, 0 harms)** | **24/24 (100.0%)** | **24/24 (100.0%, 0 harms)** | Gate routing jumped **19/24 -> 24/24** (0% distractor FP, 0 wasted distractor tokens). Fresh: **8/8 vs B0 4/8**; overall vs B0: McNemar 5–0 ($p=0.0625$). |

## M2 — MemDev-Bench Full / Stratified Evaluation (Pending Local Docker Execution)
- **Status**: `TODO`
