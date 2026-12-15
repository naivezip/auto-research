# Auto-Research Monorepo

Consolidated research monorepo for cross-session coding agent memory and personal agent memory built with ARIS and `naivezip/obelisk`.

## Active Research Projects

| Directory | Project | Focus | Status |
| :--- | :--- | :--- | :--- |
| [`obelisk-self-evo/`](obelisk-self-evo/) | **TraceGate** | Drift-resilient procedural span reuse via zero-LLM structured applicability predicates, git-diff edit-stripping degradation, and episode-capped $k=2$ local revocation. | M0–M4 complete on Jetson (`N=102` SWE-bench Verified × 2 model families, M3 ablations, M4 live revocation). |
| [`obelisk-aux-memory-agent/`](obelisk-aux-memory-agent/) | **Lazy-Scout** | Signposted mid-session memory pull via a harness-bounded auxiliary memory agent and negative counterfactual failure boundaries (`Anti-Pattern Guard`). | M0 spine, production Obelisk SQLite adapter, and M1 CLI runner verified (`unittest`). |
| [`evomembench-agent/`](evomembench-agent/) | **LexiSQL vs. DenseRAG** | Deconfounding relational state hygiene (active-set slot superseding, hard scope filtering, read-time abstention) from retrieval backends (`SQLite+FTS5` vs. `HybridDense`) on DreamBench-SWE `v2.1` and EvoMemBench. | Idea locked via cold-context AC review; `FINAL_PROPOSAL.md` and 40-task Minimal Killer Pilot (`EXPERIMENT_PLAN.md`) ready for M0 implementation. |

## Shared Research Workspace

- [`research-wiki/`](research-wiki/) — Literature wiki, gap map (`G1`–`G7`), citation graph, and query pack.
- [`papers/`](papers/) — Reference PDFs.
- [`idea-stage/`](idea-stage/) & [`refine-logs/`](refine-logs/) — Upstream idea discovery, novelty checks, and refinement traces.
- [`harness-evolution/`](harness-evolution/) — Shared harness evolution notes and artifacts.
- [`MANIFEST.md`](MANIFEST.md) & [`RESEARCH_BRIEF.md`](RESEARCH_BRIEF.md) — Research output manifest and project brief.

## Quick Verification

```bash
# TraceGate (obelisk-self-evo) deterministic tests
python3 -m unittest discover -s obelisk-self-evo/tests -v

# Lazy-Scout (obelisk-aux-memory-agent) deterministic & Obelisk schema e2e tests
python3 -m unittest discover -s obelisk-aux-memory-agent/tests -v
```
