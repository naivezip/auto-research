# Local M2 / M3 / M4 Execution Runbook (TraceGate)

This runbook bridges the cloud-verified ARIS harness (`scripts/run_m2_m3_m4_harness.py` + `scripts/analyze_m2_results.py`) to your local workstation (RTX 5060 8GB Ollama) or a CPU server (8–16 vCPU, 32 GB RAM, 100–200 GB SSD + Docker/venv).

## 0. Step 0 — Prepare Stratified Task JSONL from MemDev-Bench or SWE-bench

Convert raw MemDev-Bench or SWE-bench Lite/Verified exports (optionally sliced to 2–3 lightweight Python repos) into the harness JSONL schema:

```bash
# Option 1: From MemDev-Bench export
python3 scripts/prepare_benchmark_jsonl.py \
  --source memdev-bench \
  --input data/memdev_bench_raw.jsonl \
  --repo-root /data/repos \
  --max-tasks 120 \
  --output data/memdev_stratified_120.jsonl

# Option 2: Lightweight slice from SWE-bench Lite/Verified (2-3 pure-Python repos, no Docker needed)
python3 scripts/prepare_benchmark_jsonl.py \
  --source swe-bench \
  --input data/swe_bench_verified.jsonl \
  --repos pytest-dev/pytest,psf/requests,pallets/flask \
  --repo-root /data/repos \
  --max-tasks 60 \
  --output data/memdev_stratified_60.jsonl
```

## 1. Input JSONL Schema (`data/memdev_stratified_120.jsonl`)

Each line in the stratified task JSONL file represents one MemDev-Bench task:

```json
{
  "task_id": "repo_x_001",
  "stratum": "high_relevance_fresh | high_relevance_drifted | distractor",
  "issue": "Issue description text...",
  "failing_cmd": "pytest tests/test_auth.py -q",
  "error_output": "KeyError: 'token_exp' in src/auth/login.py:42",
  "target_scope": "src/auth/login.py",
  "repo_path": "/abs/path/to/checked_out_repo",
  "verify_cmd": "pytest tests/test_auth.py -q",
  "changed_files": ["src/auth/login.py"]
}
```
- Omit `changed_files` when running against real git repositories so `gate.py` computes live `git diff --name-status <provenance_commit>..HEAD`.
- For `m4_longitudinal`, order tasks chronologically and include `"is_stale_span": true|false` so the harness tracks False-Positive Eviction Rate alongside the `k=2` repeat-failure bound.

## 2. Step 1 — Zero-Cost Pre-Flight Diagnostic (`$0`, CPU-Only)

Verify routing rates (`High-Relevance Trigger >= 20%`, `Distractor Trigger <= 15%`), natural drift rate, and strict `<= 600` token parity before spending any API budget:

```bash
python3 scripts/run_m2_m3_m4_harness.py \
  --suite m2 \
  --tasks data/memdev_stratified_120.jsonl \
  --obelisk-db ~/.obelisk/obelisk.sqlite \
  --store-db results/tracegate_m2.sqlite \
  --dry-run \
  --output results/m2_dry_diagnostics.json
```

## 3. Step 2 — Run Block 2 (`M2` Main 2×2, 6 Arms)

### Option A: Local RTX 5060 via Ollama (`$0`)
```bash
ollama pull qwen2.5-coder:7b
python3 scripts/run_m2_m3_m4_harness.py \
  --suite m2 \
  --tasks data/memdev_stratified_120.jsonl \
  --obelisk-db ~/.obelisk/obelisk.sqlite \
  --store-db results/tracegate_m2.sqlite \
  --backend ollama --model qwen2.5-coder:7b \
  --max-tokens 4096 \
  --checkpoint results/m2_ollama_ckpt.jsonl \
  --output results/m2_main_ollama.json
```

### Option B: OpenAI-Compatible API (e.g., DeepSeek / Frontier Backbone)
```bash
export OPENAI_API_KEY="sk-..."
python3 scripts/run_m2_m3_m4_harness.py \
  --suite m2 \
  --tasks data/memdev_stratified_120.jsonl \
  --obelisk-db ~/.obelisk/obelisk.sqlite \
  --store-db results/tracegate_m2.sqlite \
  --backend openai --base-url https://api.deepseek.com/v1 --model deepseek-chat \
  --max-tokens 4096 \
  --checkpoint results/m2_deepseek_ckpt.jsonl \
  --output results/m2_main_deepseek.json
```

## 4. Step 3 — Run Block 3 (`M3` 1D Ablations on 60-Task Subset)

```bash
for SUITE in m3_drift m3_timing m3_fallback; do
  python3 scripts/run_m2_m3_m4_harness.py \
    --suite "$SUITE" \
    --tasks data/memdev_ablation_60.jsonl \
    --store-db results/tracegate_m2.sqlite \
    --backend openai --base-url https://api.deepseek.com/v1 --model deepseek-chat \
    --max-tokens 4096 \
    --checkpoint "results/${SUITE}_ckpt.jsonl" \
    --output "results/${SUITE}_results.json"
done
```

## 5. Step 4 — Statistical Analysis, LaTeX Tables & Pareto Frontier

```bash
python3 scripts/analyze_m2_results.py \
  --input results/m2_main_deepseek.json \
  --output-json results/m2_statistical_analysis.json \
  --output-tex results/table_m2_main.tex \
  --output-fig results/fig_pareto_frontier.png
```

Once `results/m2_statistical_analysis.json` and `results/m3_*_results.json` are pushed back to this branch, invoke ARIS `/result-to-claim` -> `/paper-write` to populate all `<!-- DATA_NEEDED: M2 ... -->` slots in `PAPER_PLAN.md` and compile the submission PDF.
