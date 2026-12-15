# Research Brief: Validity-Scoped, Context-Residual Agent Memory on EvoMemBench (NeurIPS 2026)

> **Branch Pivot Note (2026-12-15)**: This branch (`aris/np-bench-agent-ext`) pivoted from `NP-Bench (2610.07261)` to **EvoMemBench (`arXiv:2605.18421v3`, NeurIPS 2026 Evaluations & Datasets Track)** as the primary top-venue benchmark target. Prior NP-Bench notes remain archived under `np-bench-agent-ext/`.

## Problem & Motivation
- **Anchor benchmark**: *EvoMemBench: Benchmarking Agent Memory from a Self-Evolving Perspective* (`arXiv:2605.18421v3`, NeurIPS 2026 E&D; repo `DSAIL-Memory/EvoMemBench`).
- **Standardized interface**: Every memory system plugs into all 6 datasets across 4 evolution axes (`INEP-KNOW`, `INEP-EXEC`, `CROSSEP-KNOW`, `CROSSEP-TOOL/WEB/EMB`) via just two Python methods: `utilize()` and `update()`, on a unified **DeepSeek-V3.2** backbone.
- **Verified failure modes across all 15 evaluated memory systems (EvoMemBench Tables 3–6)**:
  1. **Universal Revision Collapse (`INEP-KNOW`)**: Every one of the 10 evaluated memory methods drops *below* No-Memory DeepSeek-V3.2 on FactConsolidation Revision (`FC-SH`: 65.0% baseline vs. best BM25 54.0%, Mem0 49.0%, A-MEM 35.0%; `FC-MH`: 10.0% baseline vs. best 7.0%).
  2. **Compression Damage & 128K Regression (`INEP-EXEC`)**: Short-term compression (`MemAgent` 26.0%, `MemoBrain` 25.0% at 16K) underperforms No-Memory (28.5%) by dropping exact tool arguments/entity references; at 128K half of memory methods regress below baseline (39.5%).
  3. **Universal Easy-Task Regression (`CROSSEP-KNOW`)**: All 15 memory methods hurt Easy tasks (52.1% baseline vs. best 50.0%, `ACE` 44.8%, `ReasoningBank` 42.7%), even though `ACE` lifts Hard from 0.0% to 13.0%.
  4. **Domain Fragility & Negative Cross-Environment Transfer (`CROSSEP-EXEC`)**: No single memory form wins across Tool / Web / Embodied domains (`ACE` collapses from 54.0% to 14.0% on Trading Bots; ALFWorld cross-env transfer frequently degrades below No-Memory).
- **Root cause**: Existing systems treat `utilize()` as *unscoped text retrieval*, injecting memories that are (a) temporally superseded, (b) redundant with or contradicted by active context (triggering *The Compliance Trap*, NeurIPS 2026 `2607.10608`), or (c) outside the current environment's affordance scope.

## Target Venue & Scope
- **Target venues**: ICML / ACL / NeurIPS / ICLR 2027.
- **Core requirement**: Single-model, **training-free**, CPU + API-friendly memory architecture plugging directly into `EvoMemBench`'s `utilize()` / `update()` interface, achieving **zero-regression selective memory** (matching/beating No-Memory where memory hurts, and matching/beating specialized memory where memory helps).

## Starting Assets
- **Official benchmark repo**: `github.com/DSAIL-Memory/EvoMemBench` (datasets bundled or on HuggingFace, pure Python + DeepSeek-V3.2 API).
- **Reusable internal design patterns**: Deterministic zero-LLM boundary gating from `obelisk-self-evo/tracegate`.
