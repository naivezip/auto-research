"""End-to-end deterministic tests against naivezip/obelisk's real production schema.sql."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cli_runner import build_real_harness  # noqa: E402


def _git(repo: Path, *args: str, env_date: str | None = None) -> str:
    env = None
    if env_date:
        env = dict(os.environ)
        env["GIT_AUTHOR_DATE"] = env_date
        env["GIT_COMMITTER_DATE"] = env_date
    res = subprocess.run(["git", *args], cwd=str(repo), env=env, capture_output=True, text=True, check=True)
    return res.stdout.strip()


def _init_real_obelisk_schema(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.executescript(
        """
        CREATE TABLE sessions (
          id TEXT PRIMARY KEY, title TEXT, project TEXT, project_path TEXT,
          started_at TEXT, ended_at TEXT, git_branch TEXT, version TEXT,
          message_count INTEGER DEFAULT 0, jsonl_path TEXT, source TEXT DEFAULT 'claude',
          started_by TEXT);
        CREATE TABLE messages (
          uuid TEXT PRIMARY KEY, session_id TEXT, type TEXT, parent_uuid TEXT,
          timestamp TEXT, role TEXT, text TEXT, content_type TEXT,
          is_meta INTEGER DEFAULT 0, visibility TEXT DEFAULT 'visible', model TEXT,
          is_sidechain INTEGER DEFAULT 0, agent_id TEXT,
          input_tokens INTEGER, output_tokens INTEGER,
          cwd TEXT, skill TEXT, turn_duration_ms INTEGER,
          source TEXT DEFAULT 'claude', harness_kind TEXT);
        CREATE TABLE tool_calls (
          id TEXT PRIMARY KEY, message_uuid TEXT, session_id TEXT,
          name TEXT, presentation TEXT DEFAULT 'default', input_json TEXT, file_path TEXT);
        CREATE TABLE tool_results (
          tool_use_id TEXT PRIMARY KEY, message_uuid TEXT, session_id TEXT,
          content TEXT, file_path TEXT, is_error INTEGER DEFAULT 0);
        CREATE TABLE memories (
          id TEXT PRIMARY KEY, session_id TEXT, project TEXT,
          message_start TEXT, message_end TEXT,
          path TEXT, anchors TEXT, summary TEXT, created_at TEXT,
          deleted_at TEXT, deleted_reason TEXT);
        """
    )
    conn.commit()
    return conn


class TestRealObeliskAdapter(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.repo = self.root / "myproj"
        self.repo.mkdir()
        self.db_path = self.root / "obelisk.sqlite"

        _git(self.repo, "init", "-b", "main")
        _git(self.repo, "config", "user.email", "test@example.com")
        _git(self.repo, "config", "user.name", "Tester")

        (self.repo / "app").mkdir()
        (self.repo / "app" / "db.py").write_text(
            "def connect_pool():\n"
            "    return 'pool'\n",
            encoding="utf-8",
        )
        _git(self.repo, "add", ".", env_date="2026-12-01T10:00:00Z")
        _git(self.repo, "commit", "-m", "initial db pool", env_date="2026-12-01T10:00:00Z")

        _git(self.repo, "checkout", "-b", "abandoned-db")
        (self.repo / "app" / "db.py").write_text("def connect_pool():\n    return 'broken'\n", encoding="utf-8")
        _git(self.repo, "add", ".", env_date="2026-12-02T10:00:00Z")
        _git(self.repo, "commit", "-m", "abandoned", env_date="2026-12-02T10:00:00Z")

        _git(self.repo, "checkout", "main")

        conn = _init_real_obelisk_schema(self.db_path)
        conn.execute(
            "INSERT INTO sessions(id, title, project, project_path, started_at, git_branch) VALUES (?, ?, ?, ?, ?, ?)",
            ("s1", "db work", "myproj", str(self.repo), "2026-12-01T11:00:00Z", "main"),
        )
        conn.execute(
            "INSERT INTO sessions(id, title, project, project_path, started_at, git_branch) VALUES (?, ?, ?, ?, ?, ?)",
            ("s_ab", "abandoned", "myproj", str(self.repo), "2026-12-02T11:00:00Z", "abandoned-db"),
        )
        conn.execute(
            "INSERT INTO messages(uuid, session_id, timestamp, role) VALUES (?, ?, ?, ?)",
            ("m1", "s1", "2026-12-01T11:05:00Z", "assistant"),
        )
        conn.execute(
            "INSERT INTO messages(uuid, session_id, timestamp, role) VALUES (?, ?, ?, ?)",
            ("m_ab", "s_ab", "2026-12-02T11:05:00Z", "assistant"),
        )
        conn.execute(
            "INSERT INTO tool_calls(id, message_uuid, session_id, name, input_json, file_path) VALUES (?, ?, ?, ?, ?, ?)",
            ("tc1", "m1", "s1", "bash", json.dumps({"command": "pytest app/db.py"}), str(self.repo / "app" / "db.py")),
        )
        conn.execute(
            "INSERT INTO tool_results(tool_use_id, message_uuid, session_id, content, file_path, is_error) VALUES (?, ?, ?, ?, ?, ?)",
            ("tc1", "m1", "s1", "Exit code 1: SQLite WAL lock contention without busy_timeout", str(self.repo / "app" / "db.py"), 1),
        )
        conn.execute(
            "INSERT INTO tool_calls(id, message_uuid, session_id, name, input_json, file_path) VALUES (?, ?, ?, ?, ?, ?)",
            ("tc_ab", "m_ab", "s_ab", "bash", json.dumps({"command": "pytest"}), str(self.repo / "app" / "db.py")),
        )
        conn.execute(
            "INSERT INTO tool_results(tool_use_id, message_uuid, session_id, content, file_path, is_error) VALUES (?, ?, ?, ?, ?, ?)",
            ("tc_ab", "m_ab", "s_ab", "Exit code 1: abandoned branch ghost error", str(self.repo / "app" / "db.py"), 1),
        )
        conn.commit()
        conn.close()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_real_schema_stage0_and_stage2_e2e(self) -> None:
        harness = build_real_harness(self.repo, self.db_path, "myproj", "negative_only")
        index = harness.turn0_signpost_index()
        self.assertIn("[HAZARD] app/db.py", index)
        self.assertNotIn("abandoned", index)

        def aux_fn(step, allowed, transcript):
            if step == 1:
                return [{"tool": "obelisk_read_span", "args": {"event_id": "tr:tc1"}}]
            return [
                {
                    "tool": "emit_cards",
                    "args": {
                        "cards": [
                            {
                                "polarity": "negative",
                                "anchor_path": "app/db.py",
                                "anchor_symbol": "connect_pool",
                                "executable_check": "pytest app/db.py",
                                "note": "Set SQLite busy_timeout to avoid WAL lock contention.",
                                "evidence_event_id": "tr:tc1",
                            }
                        ]
                    },
                }
            ]

        decision = harness.ask_project_memory("check db pool traps", ["app/db.py"], aux_fn)
        self.assertEqual(len(decision.accepted), 1)
        self.assertEqual(decision.accepted[0].status_tag, "[ACTIVE_HAZARD]")
        self.assertIn("busy_timeout", decision.rendered_text)


if __name__ == "__main__":
    unittest.main()
