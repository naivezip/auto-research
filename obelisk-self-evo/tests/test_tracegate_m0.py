"""M0 Deterministic Unit & Integration Test Suite for TraceGate (CPU-only, $0)."""

from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tracegate import (
    TraceGateStore,
    detect_git_drift,
    evaluate_gate,
    extract_records_from_events,
    list_session_ids,
    load_session_events,
    normalize_cmd_family,
    normalize_error_class,
)


def _create_obelisk_fixture_db(db_path: Path) -> None:
    """Create a minimal SQLite DB matching naivezip/obelisk's real schema.md."""
    conn = sqlite3.connect(db_path)
    conn.executescript(
        """
        CREATE TABLE sessions (
            id TEXT PRIMARY KEY,
            title TEXT,
            project TEXT,
            project_path TEXT,
            started_at TEXT,
            ended_at TEXT,
            git_branch TEXT,
            source TEXT
        );
        CREATE TABLE messages (
            uuid TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            role TEXT,
            timestamp TEXT,
            text TEXT,
            content_type TEXT,
            is_meta INTEGER DEFAULT 0,
            visibility TEXT DEFAULT 'visible',
            cwd TEXT,
            source TEXT
        );
        CREATE TABLE tool_calls (
            id TEXT PRIMARY KEY,
            message_uuid TEXT NOT NULL,
            session_id TEXT NOT NULL,
            name TEXT NOT NULL,
            input_json TEXT,
            file_path TEXT
        );
        CREATE TABLE tool_results (
            tool_use_id TEXT PRIMARY KEY,
            message_uuid TEXT NOT NULL,
            session_id TEXT NOT NULL,
            content TEXT,
            file_path TEXT,
            is_error INTEGER DEFAULT 0
        );
        """
    )

    conn.execute(
        "INSERT INTO sessions VALUES ('sess_1', 'Fix auth KeyError', 'demo-repo', '/repo', '2026-12-10T10:00:00Z', '2026-12-10T10:05:00Z', 'main', 'claude')"
    )

    # Sequence:
    # 1. pytest fails with KeyError in src/auth/token.py
    # 2. 4 read probes (should keep only last m=3 targeting witness_files/target_scope, ignoring unrelated README.md)
    # 3. Dead-end edit on src/auth/scratch.py followed by git checkout -- src/auth/scratch.py (must be excluded)
    # 4. Unrelated interleaved edit on docs/notes.md (must be excluded by witness_files intersection)
    # 5. Winning edit on src/auth/token.py
    # 6. pytest turns green
    steps = [
        ("m1", "2026-12-10T10:00:01Z", "tc1", "Bash", {"command": "pytest -vv tests/test_auth.py"}, None,
         'Traceback (most recent call last):\n  File "src/auth/token.py", line 42, in parse\n    return payload["sub"]\nKeyError: \'sub\'', 1),
        ("m2", "2026-12-10T10:00:10Z", "tc2", "Read", {"file_path": "README.md"}, "README.md", "docs", 0),
        ("m3", "2026-12-10T10:00:15Z", "tc3", "Read", {"file_path": "src/auth/config.py"}, "src/auth/config.py", "cfg", 0),
        ("m4", "2026-12-10T10:00:20Z", "tc4", "Read", {"file_path": "src/auth/token.py"}, "src/auth/token.py", "def parse...", 0),
        ("m5", "2026-12-10T10:00:25Z", "tc5", "Grep", {"file_path": "src/auth/validator.py"}, "src/auth/validator.py", "sub", 0),
        ("m6", "2026-12-10T10:00:30Z", "tc6", "Bash", {"command": "git show HEAD:src/auth/token.py"}, None, "old token", 0),
        ("m7", "2026-12-10T10:00:35Z", "tc7", "Edit", {"file_path": "src/auth/scratch.py", "old_string": "a", "new_string": "b"}, "src/auth/scratch.py", "ok", 0),
        ("m8", "2026-12-10T10:00:40Z", "tc8", "Bash", {"command": "git checkout -- src/auth/scratch.py"}, None, "reverted", 0),
        ("m9", "2026-12-10T10:00:45Z", "tc9", "Edit", {"file_path": "docs/notes.md", "old_string": "x", "new_string": "y"}, "docs/notes.md", "ok", 0),
        ("m10", "2026-12-10T10:00:50Z", "tc10", "Edit", {"file_path": "src/auth/token.py", "old_string": 'return payload["sub"]', "new_string": 'return payload.get("sub", "")'}, "src/auth/token.py", "ok", 0),
        ("m11", "2026-12-10T10:01:00Z", "tc11", "Bash", {"command": "pytest tests/test_auth.py"}, None, "1 passed in 0.12s", 0),
    ]

    for m_uuid, ts, tc_id, name, inp, fpath, res, is_err in steps:
        conn.execute(
            "INSERT INTO messages VALUES (?, 'sess_1', 'assistant', ?, '', 'tool_use', 0, 'visible', '/repo', 'claude')",
            (m_uuid, ts),
        )
        conn.execute(
            "INSERT INTO tool_calls VALUES (?, ?, 'sess_1', ?, ?, ?)",
            (tc_id, m_uuid, name, json.dumps(inp), fpath),
        )
        conn.execute(
            "INSERT INTO tool_results VALUES (?, ?, 'sess_1', ?, ?, ?)",
            (tc_id, m_uuid, res, fpath, is_err),
        )

    conn.commit()
    conn.close()


class TestTraceGateM0(unittest.TestCase):
    def test_normalization_rules(self) -> None:
        self.assertEqual(normalize_cmd_family("PYTHONPATH=. pytest -vv tests/a.py"), "pytest")
        self.assertEqual(normalize_cmd_family("cd app && python3 -m pytest -q"), "python -m pytest")
        self.assertEqual(normalize_cmd_family("cargo test --nocapture"), "cargo test")
        self.assertEqual(normalize_error_class("Traceback...\nKeyError: 'sub'"), "KeyError")
        self.assertEqual(normalize_error_class("src/a.ts(1,2): error TS2322: Type"), "TS2322")

    def test_obelisk_extraction_and_witness_intersection(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "obelisk.sqlite"
            _create_obelisk_fixture_db(db)

            self.assertEqual(list_session_ids(db), ["sess_1"])
            events = load_session_events(db, "sess_1")
            records = extract_records_from_events(events, provenance_commit="abc1234")

            self.assertEqual(len(records), 1)
            rec = records[0]
            self.assertEqual(rec.predicate.error_class, "KeyError")
            self.assertEqual(rec.predicate.cmd_family, "pytest")
            self.assertEqual(rec.predicate.target_scope, "src/auth")
            # Witness intersection excludes docs/notes.md (interleaved) and src/auth/scratch.py (reverted)
            self.assertEqual(rec.witness_files, ["src/auth/token.py"])
            # Diagnostic probes exclude README.md and cap at last m=3
            self.assertEqual(len(rec.span.diagnostic_probes), 3)
            self.assertFalse(any("README.md" in p for p in rec.span.diagnostic_probes))
            self.assertIn('payload.get("sub", "")', rec.span.net_edit_diff)
            self.assertNotIn("docs/notes.md", rec.span.net_edit_diff)

    def test_git_drift_triggers_edit_stripping_degradation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", str(repo)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "test@example.com"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Tester"], check=True)

            (repo / "src" / "auth").mkdir(parents=True)
            target = repo / "src" / "auth" / "token.py"
            target.write_text('def parse(p): return p["sub"]\n')
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", "init"], check=True, capture_output=True)
            base_sha = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()

            db = Path(td) / "obelisk.sqlite"
            _create_obelisk_fixture_db(db)
            records = extract_records_from_events(load_session_events(db, "sess_1"), provenance_commit=base_sha)

            # 1. Fresh state -> PASS_FRESH with Net Recovery Edit intact & <= 600 tokens
            fresh = evaluate_gate(records, "KeyError", "pytest", "src/auth/token.py", repo_path=repo)
            self.assertEqual(fresh.status, "PASS_FRESH")
            self.assertIn("Net Recovery Edit:", fresh.hydrated_prompt)
            self.assertLessEqual(fresh.estimated_tokens, 650)

            # 2. Mismatched error_class -> ABSTAIN (default-safe silence)
            abstain = evaluate_gate(records, "ValueError", "pytest", "src/auth/token.py", repo_path=repo)
            self.assertEqual(abstain.status, "ABSTAIN")
            self.assertEqual(abstain.hydrated_prompt, "")

            # 3. Mutate witness file in git -> PASS_DRIFTED with edit stripped!
            target.write_text('def parse(p): return p.get("subject")\n')
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", "refactor token"], check=True, capture_output=True)

            self.assertEqual(detect_git_drift(repo, base_sha, ["src/auth/token.py"]), ["src/auth/token.py"])
            drifted = evaluate_gate(records, "KeyError", "pytest", "src/auth/token.py", repo_path=repo)
            self.assertEqual(drifted.status, "PASS_DRIFTED")
            self.assertIn("DRIFTED_WITNESS: EDIT_OMITTED", drifted.hydrated_prompt)
            self.assertNotIn("Net Recovery Edit:", drifted.hydrated_prompt)
            self.assertIn("Diagnostic Probes", drifted.hydrated_prompt)

    def test_episode_capped_k2_revocation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ob_db = Path(td) / "obelisk.sqlite"
            _create_obelisk_fixture_db(ob_db)
            rec = extract_records_from_events(load_session_events(ob_db, "sess_1"))[0]

            store = TraceGateStore(Path(td) / "tracegate.sqlite", revoke_threshold_k=2)
            store.upsert_record(rec)
            rid = rec.record_id

            # Episode 1: pre-edit repro re-run must be IGNORED
            store.mark_episode_injected(rid, "ep1")
            self.assertFalse(store.record_cmd_rerun(rid, "ep1", "KeyError"))

            # Episode 1: edit happens, then first re-run still fails with KeyError -> 1 disconfirmation
            store.mark_episode_edit(rid, "ep1")
            self.assertFalse(store.record_cmd_rerun(rid, "ep1", "KeyError"))
            # Second retry in SAME episode must NOT trigger revocation (capped at 1/episode)
            self.assertFalse(store.record_cmd_rerun(rid, "ep1", "KeyError"))
            self.assertEqual(len(store.list_active_records()), 1)

            # Episode 2: edit + same KeyError persists -> reaches k=2 distinct episodes -> REVOKED!
            store.mark_episode_injected(rid, "ep2")
            store.mark_episode_edit(rid, "ep2")
            self.assertTrue(store.record_cmd_rerun(rid, "ep2", "KeyError"))
            self.assertEqual(len(store.list_active_records()), 0)


if __name__ == "__main__":
    unittest.main()
