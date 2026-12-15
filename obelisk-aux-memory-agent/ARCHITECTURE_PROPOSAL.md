# Architecture Proposal: `Obelisk-Scout` — Harness-Bounded Auxiliary Memory Agent & Module

`[ARIS effort: balanced | assurance: draft]`

## 1. Design Thesis: Agent vs. Module — An Escalating Auxiliary Architecture
Rather than forcing a binary choice between a **stateless Auxiliary Module** (cheap, fast, low recall on ambiguous prompts) and a **tool-using Auxiliary Memory Agent** (higher recall, higher latency/cost risk), `Obelisk-Scout` defines a **3-tier Harness-Gated Auxiliary Architecture** that escalates compute strictly on demand:

| Tier | Mode | Trigger Condition | Aux LLM Calls | Latency / Budget Target |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 0** | **Zero-LLM Abstain** | Clean repo + 0 causal Obelisk hits matching prompt/dirty paths | `0` | `< 50 ms`, `0` tokens |
| **Tier 1** | **Auxiliary Module (1-Shot Selector)** | High-precision narrow hit set (e.g., `<= 8` causal spans localized to `<= 2` files) | `1` (structured JSON) | `< 1.2 s`, `<= 2k` aux input tokens |
| **Tier 2** | **Auxiliary Memory Agent (Bounded Micro-Loop)** | Underspecified prompt, multi-module dirty tree, or high-entropy/ambiguous hit set | `2–3` max steps (hard cap) | `< 3.5 s`, `<= 5k` aux total tokens |

All tiers converge into the same **Deterministic Harness Verification Gate** and emit a **Turn-0 Project Briefing Pack** (`<= 800 tokens`) for the main coding agent.

---

## 2. Internal Design of the Auxiliary Memory Agent (Tier 2)

### 2.1 Role & Cognitive Division of Labor
- **Main Coding Agent**: Owns planning, editing, debugging, and verification. Never wastes early turns grepping raw session logs or reconstructing project history.
- **Auxiliary Memory Agent (`Scout`)**: Acts as a **read-only, evidence-bound project archivist**. Its sole job at Turn 0 is to answer four questions for the main agent:
  1. **Active WIP & Blockers**: What was left unfinished or failing in recent causally valid sessions?
  2. **Project Invariants**: Which cross-module contracts, design rules, or ownership boundaries affect the target area?
  3. **Non-Standard Conventions**: What repo-specific build/test/env quirks will trip up a fresh agent?
  4. **Known Pitfalls (Negative Constraints)**: What approaches were already tried and failed in Obelisk history?

### 2.2 Harness-Constrained Typed Tool Surface (Read-Only Sandbox)
The harness exposes **only 6 deterministic, metered, read-only tools** to the Auxiliary Memory Agent. Crucially, **Git DAG causal filtering (`git merge-base --is-ancestor`) is enforced inside the tool wrapper**, so the auxiliary AI is physically prevented from reading memories from abandoned or unmerged branches:

1. `obelisk_search(query: str, path_prefix?: str, event_types?: list, limit: int = 8)`
   - Runs FTS5 over `~/.obelisk/obelisk.sqlite` pre-filtered to `repo_id` and causal ancestors of `HEAD`. Returns compact event headers (`event_id`, `commit_sha`, `timestamp`, `event_type`, `anchor_paths`, `snippet`).
2. `obelisk_read_span(event_id: str, max_chars: int = 1200)`
   - Fetches the bounded raw content of a specific event; records `event_id` in the harness's `observed_event_ids` ledger.
3. `repo_state_snapshot()`
   - Returns current branch, `HEAD` SHA, dirty/staged files (`git status --porcelain`), and last `N=5` commit subjects.
4. `repo_peek_structure(path: str, depth: int = 2)`
   - Lists directory tree or file outline (Python/TS top-level symbols) to resolve vague user references to concrete files/symbols.
5. `emit_briefing(cards: list[MemoryCard])`
   - Terminates the loop and submits candidate `MemoryCard`s to the mechanical verification gate.
6. `abstain(reason: str)`
   - Explicitly exits with an empty briefing when retrieved history is irrelevant or superseded.

### 2.3 Bounded Execution Policy (3-Step Micro-Loop)
To prevent ReAct meandering, the harness enforces a finite state machine over the Auxiliary Memory Agent:
- **Step 1 (Orient & Probe)**: Receives `{opening_prompt, repo_state_snapshot, initial_fts_hits}`. Decides to either `abstain`, `emit_briefing` immediately (collapsing to Tier 1), or issue up to 3 parallel `obelisk_search` / `obelisk_read_span` / `repo_peek_structure` calls to close specific context gaps.
- **Step 2 (Cross-Check & Gather)**: Inspects returned spans/symbols, resolves conflicts across timestamps (newer causal commit overrides older), and optionally fetches 1–2 missing spans.
- **Step 3 (Forced Distill / Emit)**: Tool mask is locked to `{emit_briefing, abstain}` only. The agent must synthesize verified `MemoryCard`s and exit.

### 2.4 Structured `MemoryCard` Schema
Every card emitted by the Auxiliary Module or Agent must conform to a strict JSON schema:
```json
{
  "category": "active_wip | invariant | convention | pitfall",
  "priority": "high | medium",
  "claim": "Concise, actionable directive (<= 40 words, no generic repo overview).",
  "evidence_event_id": "evt_...",
  "anchor_paths": ["src/auth/token.py"],
  "anchor_symbols": ["verify_jwt_claims"],
  "why_relevant_to_task": "1-sentence link to opening prompt or dirty working tree."
}
```

---

## 3. Harness Constraints (Proof-Checker & Budget Controller)
The auxiliary AI is treated strictly as an **untrusted proposer**. Before injection into the main agent's Turn-0 prompt, the deterministic harness runs 6 hard gates:

1. **Observed-Provenance Gate**: `evidence_event_id` MUST exist in the harness's `observed_event_ids` set from this run (prevents fabricated event IDs).
2. **Causal Ancestry Gate**: Event commit MUST be an ancestor of `HEAD` (enforced at both read-time and emit-time).
3. **Live Anchor Gate**: Every `anchor_paths` entry must exist on disk; `anchor_symbols` must exist in AST definitions (not comments/strings).
4. **Drift Classification Gate**: `git diff` between `event_commit..HEAD` classifies each card as `FRESH` (untouched), `DRIFTED` (annotated with warning), or `DROP` (symbol deleted / file heavily rewritten).
5. **Anti-Overview & Deduplication Gate**: Rejects generic project descriptions ("This repo is a...") and merges duplicate claims targeting the same anchor.
6. **Hard Token Ceiling**: Renders surviving cards into a compact Turn-0 `<project_briefing>` block capped at `<= 800 tokens` (or `0 tokens` on abstain).

---

## 4. Optional Extension: Dual-Phase Consolidation (Offline + Online)
To further reduce Turn-0 latency on large repos, the Auxiliary Module can operate in two decoupled phases (inspired by Sleep-time Compute & MemFolder):
- **Phase A — Session-End Distillation (Async / Offline)**: When a coding session closes, a lightweight auxiliary pass extracts candidate `convention` / `pitfall` / `invariant` records into an indexed Obelisk side-table (`distilled_memories`), tagged with `commit_sha` and `anchor_paths`.
- **Phase B — Turn-0 `Obelisk-Scout` (Sync / Online)**: Queries both `distilled_memories` and raw recent trajectories, using the bounded 1–3 step loop only to verify, resolve gaps, and assemble the task-conditioned Turn-0 briefing.

---

## 5. Planned Ablation & Evaluation Matrix (W1.5 Preview)
| System Variant | Description | What It Isolates |
| :--- | :--- | :--- |
| `B0: No Memory` | Vanilla main coding agent | Cold-start baseline |
| `B1: Static AGENTS.md` | Repo-level static context file | Static overview tax |
| `B2: Unconstrained Aux Agent` | Open-ended ReAct memory agent (no harness gates/caps) | Value of harness constraints (cost, drift, hallucination) |
| `A1: Tier-1 Module Only` | 1-shot auxiliary LLM selector + harness gates | Recall gap on underspecified prompts |
| `A2: Full Obelisk-Scout (Tier 0/1/2)` | Adaptive escalating Auxiliary Memory Agent + harness gates | Full system ROI (awareness vs. latency/cost) |
