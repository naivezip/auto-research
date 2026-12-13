# TraceGate (Obelisk Reference Implementation)

Drift-Resilient Procedural Span Reuse via Structured Applicability Predicates (`FINAL_PROPOSAL.md`, `EXPERIMENT_PLAN.md`).

## Directory Layout
- `tracegate/models.py`: Typed dataclasses (`Predicate`, `RecoverySpan`, `TraceGateRecord`, `GateDecision`).
- `tracegate/obelisk_reader.py`: Read-only adapter aligned to `naivezip/obelisk`'s canonical SQLite schema (`sessions`, `messages`, `tool_calls`, `tool_results`).
- `tracegate/extractor.py`: Zero-LLM rule-based extractor (`{error_class, cmd_family, target_scope}`, `witness_files` intersection, last $m=3$ read-only probes, 600-token cap, provenance `PASS` self-check).
- `tracegate/gate.py`: $O(1)$ deterministic applicability gate (`PASS_FRESH` / `PASS_DRIFTED` / `ABSTAIN`) + zero-LLM `git diff` edit-stripping degradation.
- `tracegate/store.py`: Separate SQLite store (`tracegate.sqlite`) with episode-capped $k=2$ post-edit local revocation.
- `tests/test_tracegate_m0.py`: Deterministic M0 unit & integration tests (CPU-only, \$0).
- `scripts/run_m1_pilot.py`: M1 40-task calibration runner supporting **local Ollama (\$0 on RTX 5060 8GB)** and **OpenAI-compatible APIs**.

## Quickstart

### 1. Run M0 Deterministic Verification (\$0, CPU-only)
```bash
python3 -m unittest discover -s tests -v
```

### 2. Run M0/M1 Zero-LLM Diagnostic Pass on Your Local Obelisk DB (\$0)
```bash
python3 scripts/run_m1_pilot.py \
  --tasks data/memdev_pilot_40.jsonl \
  --obelisk-db ~/.obelisk/obelisk.sqlite \
  --dry-run \
  --output results/m1_dry_diagnostics.json
```

### 3. Run M1 Pilot on Local RTX 5060 via Ollama (\$0)
```bash
ollama pull qwen2.5-coder:7b
python3 scripts/run_m1_pilot.py \
  --tasks data/memdev_pilot_40.jsonl \
  --obelisk-db ~/.obelisk/obelisk.sqlite \
  --backend ollama --model qwen2.5-coder:7b \
  --output results/m1_pilot_ollama.json
```
