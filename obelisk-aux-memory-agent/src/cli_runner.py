"""CLI & OpenAI-compatible AuxStepFn runner for Lazy-Scout M1 local pilots.

Usage:
  1) Zero-LLM Stage 0 signpost inspection on a local repo + ~/.obelisk/obelisk.sqlite:
     python3 src/cli_runner.py --repo /path/to/repo --db ~/.obelisk/obelisk.sqlite --project '*' --dry-run

  2) Live 3-step Auxiliary Memory Agent invocation (any OpenAI-compatible endpoint):
     LAZY_SCOUT_API_BASE=https://api.openai.com/v1 \
     LAZY_SCOUT_API_KEY=... \
     LAZY_SCOUT_MODEL=gpt-4o-mini \
     python3 src/cli_runner.py --repo /path/to/repo --db ~/.obelisk/obelisk.sqlite \
       --arm negative_only --question "Any traps in src/auth.py?" --paths src/auth.py
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import time
import urllib.request
from typing import Any, Dict, List, Sequence

from lazy_scout import LazyScoutHarness, PolarityArm
from obelisk_adapter import RealObeliskStore

AUX_SYSTEM_PROMPT = """You are Lazy-Scout, a read-only Auxiliary Memory Agent bounded to 3 steps.
Your ONLY job is to inspect Obelisk execution history and emit verified, concise MemoryCards
for the main coding agent, or abstain if nothing causally relevant survives.

Return STRICT JSON only: {"calls": [{"tool": "<name>", "args": {...}}]}
Available tools depend on `allowed_tools` for the current step:
- obelisk_search(query, path_prefix?, limit?)
- obelisk_read_span(event_id, max_chars?)
- repo_peek_symbols(path)
- emit_cards(cards: [{polarity, anchor_path, anchor_symbol?, executable_check, note, evidence_event_id}])
- abstain(reason)

Rules:
1. Every `evidence_event_id` MUST be read via `obelisk_read_span` first.
2. Never emit generic repository overviews. Keep `note` <= 35 words.
3. On Step 3, ONLY `emit_cards` or `abstain` is permitted.
"""


@dataclass
class AuxCostTracker:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    wall_ms: float = 0.0
    usd_per_1m_in: float = 0.15
    usd_per_1m_out: float = 0.60

    @property
    def total_usd(self) -> float:
        return (
            self.prompt_tokens * self.usd_per_1m_in
            + self.completion_tokens * self.usd_per_1m_out
        ) / 1_000_000.0


def make_openai_compat_aux_fn(
    api_base: str,
    api_key: str,
    model: str,
    cost_tracker: AuxCostTracker,
) -> Any:
    """Create a stdlib-only OpenAI-compatible AuxStepFn with token & latency accounting."""
    endpoint = api_base.rstrip("/") + "/chat/completions"

    def aux_step_fn(step: int, allowed_tools: Sequence[str], transcript: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        user_payload = json.dumps(
            {"step": step, "allowed_tools": list(allowed_tools), "transcript": transcript},
            ensure_ascii=False,
        )
        body = json.dumps(
            {
                "model": model,
                "temperature": 0.0,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": AUX_SYSTEM_PROMPT},
                    {"role": "user", "content": user_payload},
                ],
            }
        ).encode("utf-8")

        req = urllib.request.Request(
            endpoint,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)",
            },
            method="POST",
        )
        t0 = time.perf_counter()
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        cost_tracker.wall_ms += (time.perf_counter() - t0) * 1000.0

        usage = data.get("usage", {})
        cost_tracker.prompt_tokens += int(usage.get("prompt_tokens", 0))
        cost_tracker.completion_tokens += int(usage.get("completion_tokens", 0))

        raw_content = data["choices"][0]["message"]["content"]
        parsed = json.loads(raw_content)
        calls = parsed.get("calls", [])
        return calls if isinstance(calls, list) else []

    return aux_step_fn


def build_real_harness(
    repo: Path,
    db_path: Path,
    project: str,
    arm: PolarityArm,
) -> LazyScoutHarness:
    harness = LazyScoutHarness(repo_root=repo, db_path=db_path, repo_id=project, arm_polarity=arm)
    harness.store = RealObeliskStore(db_path=db_path, project_filter=project, git=harness.git)
    return harness


def main() -> None:
    parser = argparse.ArgumentParser(description="Lazy-Scout M1 CLI runner over real Obelisk SQLite DB.")
    parser.add_argument("--repo", type=Path, required=True, help="Path to local Git repository")
    parser.add_argument("--db", type=Path, default=Path.home() / ".obelisk" / "obelisk.sqlite")
    parser.add_argument("--project", type=str, default="*", help="Obelisk project name or '*'")
    parser.add_argument(
        "--arm",
        type=str,
        default="negative_only",
        choices=["negative_only", "positive_only", "anchored_mixed"],
    )
    parser.add_argument("--dry-run", action="store_true", help="Only print Stage 0 Turn-0 signposts (0 LLM calls)")
    parser.add_argument("--question", type=str, default="", help="Mid-session question for ask_project_memory")
    parser.add_argument("--paths", nargs="*", default=[], help="Touched relative file paths")
    parser.add_argument("--recent-error", type=str, default=None, help="Optional stderr (marks invocation reactive)")
    args = parser.parse_args()

    harness = build_real_harness(args.repo, args.db, args.project, args.arm)
    signposts = harness.turn0_signpost_index()
    print("=== Stage 0 Turn-0 Signposts (0 LLM calls) ===")
    print(signposts or "(empty: 0 tokens)")

    if args.dry_run:
        return

    api_base = os.environ.get("LAZY_SCOUT_API_BASE", "")
    api_key = os.environ.get("LAZY_SCOUT_API_KEY", "")
    model = os.environ.get("LAZY_SCOUT_MODEL", "")
    if not (api_base and api_key and model):
        raise SystemExit(
            "Set LAZY_SCOUT_API_BASE, LAZY_SCOUT_API_KEY, and LAZY_SCOUT_MODEL to run live Stage 2 queries, "
            "or pass --dry-run for Stage 0 inspection."
        )

    tracker = AuxCostTracker()
    aux_fn = make_openai_compat_aux_fn(api_base, api_key, model, tracker)
    decision = harness.ask_project_memory(
        question=args.question or "Check historical hazards and constraints for touched paths.",
        touched_paths=args.paths,
        aux_step_fn=aux_fn,
        recent_error=args.recent_error,
    )
    print("\n=== Stage 3 Verified Output ===")
    print(decision.rendered_text or "(abstained / 0 surviving cards)")
    print("\n=== Cost & Telemetry ===")
    print(
        json.dumps(
            {
                "aux_prompt_tokens": tracker.prompt_tokens,
                "aux_completion_tokens": tracker.completion_tokens,
                "aux_wall_ms": round(tracker.wall_ms, 1),
                "aux_est_usd": round(tracker.total_usd, 6),
                "telemetry": json.loads(harness.export_telemetry_json()),
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
