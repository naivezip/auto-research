# TraceGate Experiment Log

> **Integrity Rule (ARIS)**: Never record estimated, simulated, or placeholder numbers as real benchmark results. Only fill metrics after executing the exact command and saving the raw JSON output.

## M0 — Sandbox Verification (Completed in Cloud VM)

- **Date**: 2026-12-13
- **Environment**: Linux sandbox (Python 3, SQLite, local git)
- **Commands Executed**:
  1. `python3 -m unittest discover -s tests -v`
     - **Result**: `Ran 4 tests in 0.057s — OK`
     - **Coverage**: Error signature normalization, Obelisk SQLite read-only extraction (`sessions` / `messages` / `tool_calls` / `tool_results` with `visibility='visible'` filter), witness-set intersection + `m=3` diagnostic probe extraction + reverted/interleaved edit filtering, real `git` repo drift detection & edit-stripping degradation, and episode-capped `k=2` post-edit revocation.
  2. `python3 scripts/run_m1_pilot.py --dry-run` (synthetic Obelisk DB + 3 sample tasks)
     - **Result**: `exit 0`
     - **Diagnostics**: `indexed_records: 1, high_relevance_triggered: 2/2, distractor_triggered: 0/1, drifted_hits: 1, fresh_hits: 1, mean_hydrated_tokens: 126.0`

## M1 — Zero-Cost / Low-Cost Local Pilot (Pending Local Execution)

- **Target Hardware**: RTX 5060 Laptop (8 GB VRAM, Ollama `qwen2.5-coder:7b`) or OpenAI-compatible API
- **Dataset**: Personal `~/.obelisk/obelisk.sqlite` or MemDev-Bench 30-task stratified pilot
- **Status**: `TODO`

| Condition | Model / Endpoint | Tasks | Trigger Rate | Distractor FP Rate | Drift-Degraded Hits | Mean Hydrated Tokens | Pass@1 / Resolve | Raw Output JSON |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `B0` (No Memory) | TODO | TODO | - | - | - | 0 | TODO | `results/m1_b0.json` |
| `B1` (Summary Reuse) | TODO | TODO | TODO | TODO | - | TODO | TODO | `results/m1_b1.json` |
| `TraceGate` (Full) | TODO | TODO | TODO | TODO | TODO | TODO | TODO | `results/m1_tracegate.json` |

## M2 — MemDev-Bench Full / Stratified Evaluation (Pending)

- **Dataset**: MemDev-Bench (`arXiv:2610.27524v1`)
- **Status**: `TODO`
- **Ablations**: `TraceGate-no-witness`, `TraceGate-no-drift`, `TraceGate-no-revocation`, `TraceGate-full`
- **Kill Criteria Check**:
  - Distractor false-positive trigger rate `< 10%`
  - Drift degradation prevents regressions on stale edits vs. blind replay
  - Mean hydrated tokens strictly bounded within budget

## Next ARIS Handoff

After running M1 locally, upload `results/m1_*.json` back to Gemini and run `/analyze-results` -> `/result-to-claim` to feed verified tables into W2/W3 paper writing.
