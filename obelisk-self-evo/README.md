# TraceGate (Obelisk Reference Implementation)

Drift-Resilient Procedural Span Reuse via Structured Applicability Predicates (`FINAL_PROPOSAL.md`, `EXPERIMENT_PLAN.md`, `PAPER_PLAN.md`).

## Directory Layout
- `tracegate/models.py`: Typed dataclasses (`Predicate`, `RecoverySpan`, `TraceGateRecord`, `GateDecision`).
- `tracegate/obelisk_reader.py`: Read-only adapter aligned to `naivezip/obelisk`'s canonical SQLite schema (`sessions`, `messages`, `tool_calls`, `tool_results`).
- `tracegate/extractor.py`: Zero-LLM rule-based extractor (`{error_class, cmd_family, target_scope}`, `witness_files` intersection, last $m=3$ read-only probes, 600-token cap, provenance `PASS` self-check).
- `tracegate/gate.py`: $O(1)$ deterministic applicability gate (`PASS_FRESH` / `PASS_DRIFTED` / `ABSTAIN`) + witness-file anchoring (v0.2) + zero-LLM `git diff` edit-stripping degradation.
- `tracegate/store.py`: Separate SQLite store (`tracegate.sqlite`) with episode-capped $k=2$ post-edit local revocation (v0.3 any-failure disconfirmation).
- `tracegate/baselines.py`: De-confounded M2 2×2 baselines (`Cell 0`, `1,1`, `1,2`, `2,1`, `2,2`, `Cross-Session Scroll`) and M3 1D ablations (4 drift policies, ambient vs lazy timing, FTS5 fallback).
- `tests/test_tracegate_m0.py` & `tests/test_m2_harness.py`: Deterministic M0 + M2/M3/M4 harness unit & CLI tests (CPU-only, \$0).
- `scripts/run_m1_pilot.py`: M1 calibration pilot runner.
- `scripts/run_m2_m3_m4_harness.py`: Unified M2/M3/M4 evaluation harness with `--dry-run`, resumable checkpoints, and isolated `git worktree` verification.
- `scripts/analyze_m2_results.py`: Statistical analysis (Wilson 95% CI, 10,000 paired bootstrap resamples, exact McNemar), LaTeX table generator, and Coverage–Harm Pareto Frontier plotter.
- `LOCAL_M2_RUNBOOK.md`: Step-by-step local execution commands for RTX 5060 (Ollama \$0) and OpenAI-compatible APIs.

## Quickstart

### 1. Run All Deterministic Verification Tests (\$0, CPU-only)
```bash
python3 -m unittest discover -s tests -v
```

### 2. Run M2 Zero-LLM Pre-Flight Diagnostics (\$0)
```bash
python3 scripts/run_m2_m3_m4_harness.py \
  --suite m2 \
  --tasks data/memdev_stratified_120.jsonl \
  --obelisk-db ~/.obelisk/obelisk.sqlite \
  --dry-run \
  --output results/m2_dry_diagnostics.json
```

### 3. Run Full M2 / M3 / M4 Benchmarks & Analysis
See `LOCAL_M2_RUNBOOK.md` for local RTX 5060 Ollama (\$0) and OpenAI-compatible API execution commands.
