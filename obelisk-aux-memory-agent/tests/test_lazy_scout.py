"""Deterministic M0 smoke & invariant tests for Lazy-Scout on real temporary Git + SQLite fixtures."""

from __future__ import annotations

import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lazy_scout import (  # noqa: E402
    SIGNPOST_TOKEN_CAP,
    LazyScoutHarness,
    estimate_tokens,
)


def _git(repo: Path, *args: str) -> str:
    res = subprocess.run(["git", *args], cwd=str(repo), capture_output=True, text=True, check=True)
    return res.stdout.strip()


def _init_obelisk_db(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.execute(
        """
        CREATE TABLE events (
            event_id TEXT PRIMARY KEY,
            repo_id TEXT,
            branch TEXT,
            commit_sha TEXT,
            timestamp REAL,
            event_type TEXT,
            polarity TEXT,
            command TEXT,
            exit_code INTEGER,
            anchor_paths TEXT,
            anchor_symbols TEXT,
            summary TEXT,
            content TEXT
        )
        """
    )
    conn.commit()
    return conn


def _insert_event(
    conn: sqlite3.Connection,
    *,
    event_id: str,
    commit_sha: str,
    timestamp: float,
    polarity: str,
    exit_code: int,
    anchor_paths: list[str],
    anchor_symbols: list[str],
    summary: str,
    content: str,
    branch: str = "main",
    command: str = "pytest",
) -> None:
    conn.execute(
        """
        INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event_id,
            "demo-repo",
            branch,
            commit_sha,
            timestamp,
            "cmd_exec",
            polarity,
            command,
            exit_code,
            json.dumps(anchor_paths),
            json.dumps(anchor_symbols),
            summary,
            content,
        ),
    )
    conn.commit()


class TestLazyScoutM0(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.db_path = self.root / "obelisk.sqlite"

        _git(self.repo, "init", "-b", "main")
        _git(self.repo, "config", "user.email", "test@example.com")
        _git(self.repo, "config", "user.name", "Tester")

        (self.repo / "src").mkdir()
        (self.repo / "src" / "token.py").write_text(
            "def verify_jwt_claims(token):\n"
            "    # requires frozen clock in tests\n"
            "    return bool(token)\n\n"
            "def parse_header(raw):\n"
            "    return raw.split(':')\n",
            encoding="utf-8",
        )
        (self.repo / "src" / "caller.py").write_text(
            "from src.token import verify_jwt_claims\n"
            "def run_auth():\n"
            "    return verify_jwt_claims('ok')\n",
            encoding="utf-8",
        )
        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-m", "init auth")
        self.c1 = _git(self.repo, "rev-parse", "HEAD")

        _git(self.repo, "checkout", "-b", "abandoned-exp")
        (self.repo / "src" / "token.py").write_text("# abandoned rewrite\n", encoding="utf-8")
        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-m", "abandoned experiment")
        self.c_abandoned = _git(self.repo, "rev-parse", "HEAD")

        _git(self.repo, "checkout", "main")
        (self.repo / "src" / "token.py").write_text(
            "def verify_jwt_claims(token):\n"
            "    # requires frozen clock in tests\n"
            "    return bool(token)\n\n"
            "def parse_header(raw):\n"
            "    return raw.strip().split(':')\n",
            encoding="utf-8",
        )
        (self.repo / "src" / "caller.py").write_text(
            "from src.token import verify_jwt_claims\n"
            "def run_auth():\n"
            "    # workaround: freeze clock before calling\n"
            "    return verify_jwt_claims('ok')\n",
            encoding="utf-8",
        )
        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-m", "fix parse_header and workaround clock skew in caller")
        self.c2 = _git(self.repo, "rev-parse", "HEAD")

        conn = _init_obelisk_db(self.db_path)
        _insert_event(
            conn,
            event_id="evt_abandoned",
            commit_sha=self.c_abandoned,
            timestamp=500.0,
            polarity="negative",
            exit_code=1,
            anchor_paths=["src/token.py"],
            anchor_symbols=["verify_jwt_claims"],
            summary="abandoned branch failure",
            content="should never be visible on main",
            branch="abandoned-exp",
        )
        _insert_event(
            conn,
            event_id="evt_jwt_trap",
            commit_sha=self.c1,
            timestamp=100.0,
            polarity="negative",
            exit_code=1,
            anchor_paths=["src/token.py"],
            anchor_symbols=["verify_jwt_claims"],
            summary="jwt clock skew failure",
            content="pytest failed with ExpiredSignatureError unless clock is frozen",
        )
        _insert_event(
            conn,
            event_id="evt_parse_bug",
            commit_sha=self.c1,
            timestamp=110.0,
            polarity="negative",
            exit_code=1,
            anchor_paths=["src/token.py"],
            anchor_symbols=["parse_header"],
            summary="parse_header whitespace bug",
            content="trailing newline broke header split",
        )
        _insert_event(
            conn,
            event_id="evt_c2_pass",
            commit_sha=self.c2,
            timestamp=200.0,
            polarity="positive",
            exit_code=0,
            anchor_paths=["src/token.py"],
            anchor_symbols=["parse_header"],
            summary="pytest auth suite green",
            content="pytest tests/test_auth.py passed after c2",
        )
        conn.close()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_stage0_git_dag_isolation_and_polarity_matching(self) -> None:
        neg_harness = LazyScoutHarness(self.repo, self.db_path, "demo-repo", arm_polarity="negative_only")
        neg_index = neg_harness.turn0_signpost_index()
        self.assertIn("[HAZARD] src/token.py", neg_index)
        self.assertNotIn("abandoned", neg_index)
        self.assertNotIn("[PATTERN]", neg_index)
        self.assertLessEqual(estimate_tokens(neg_index), SIGNPOST_TOKEN_CAP)

        pos_harness = LazyScoutHarness(self.repo, self.db_path, "demo-repo", arm_polarity="positive_only")
        pos_index = pos_harness.turn0_signpost_index()
        self.assertIn("[PATTERN] src/token.py", pos_index)
        self.assertNotIn("[HAZARD]", pos_index)
        self.assertLessEqual(estimate_tokens(pos_index), SIGNPOST_TOKEN_CAP)

    def test_stage2_fsm_locks_step3_and_blocks_disallowed_tools(self) -> None:
        harness = LazyScoutHarness(self.repo, self.db_path, "demo-repo", arm_polarity="negative_only")

        def rogue_aux(step, allowed, transcript):
            return [{"tool": "obelisk_search", "args": {"query": "jwt"}}]

        decision = harness.ask_project_memory("check auth", ["src/token.py"], rogue_aux)
        self.assertEqual(len(decision.accepted), 0)
        self.assertTrue(harness.telemetry[-1].abstained)
        self.assertIn("fsm_tool_mask_violation", harness.telemetry[-1].abstain_reason or "")
        self.assertEqual(harness.telemetry[-1].aux_steps_used, 3)

    def test_stage3_observed_provenance_and_diff_conditioned_ghost_tagging(self) -> None:
        harness = LazyScoutHarness(self.repo, self.db_path, "demo-repo", arm_polarity="negative_only")

        def honest_aux(step, allowed, transcript):
            if step == 1:
                return [
                    {"tool": "obelisk_read_span", "args": {"event_id": "evt_jwt_trap"}},
                    {"tool": "obelisk_read_span", "args": {"event_id": "evt_parse_bug"}},
                ]
            return [
                {
                    "tool": "emit_cards",
                    "args": {
                        "cards": [
                            {
                                "polarity": "negative",
                                "anchor_path": "src/token.py",
                                "anchor_symbol": "verify_jwt_claims",
                                "executable_check": "pytest -k jwt",
                                "note": "Freeze clock in tests before calling verify_jwt_claims.",
                                "evidence_event_id": "evt_jwt_trap",
                            },
                            {
                                "polarity": "negative",
                                "anchor_path": "src/token.py",
                                "anchor_symbol": "parse_header",
                                "executable_check": "pytest -k header",
                                "note": "Trailing whitespace breaks parse_header.",
                                "evidence_event_id": "evt_parse_bug",
                            },
                            {
                                "polarity": "negative",
                                "anchor_path": "src/token.py",
                                "anchor_symbol": "verify_jwt_claims",
                                "executable_check": "pytest",
                                "note": "Hallucinated warning.",
                                "evidence_event_id": "evt_hallucinated_999",
                            },
                        ]
                    },
                }
            ]

        decision = harness.ask_project_memory(
            question="Any traps in token.py?",
            touched_paths=["src/token.py"],
            aux_step_fn=honest_aux,
            recent_error=None,
        )
        self.assertEqual(len(decision.accepted), 1)
        self.assertEqual(decision.accepted[0].evidence_event_id, "evt_jwt_trap")
        self.assertEqual(decision.accepted[0].status_tag, "[TRAP — prior workaround passed]")

        dropped_reasons = {d["evidence_event_id"]: d["reason"] for d in decision.dropped}
        self.assertEqual(dropped_reasons["evt_parse_bug"], "FIXED_IN_CODE")
        self.assertEqual(dropped_reasons["evt_hallucinated_999"], "unobserved_provenance")

        rec = harness.telemetry[-1]
        self.assertEqual(rec.mode, "proactive")
        self.assertEqual(rec.accepted_count, 1)


if __name__ == "__main__":
    unittest.main()
