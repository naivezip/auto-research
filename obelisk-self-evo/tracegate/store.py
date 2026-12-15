"""SQLite persistence and episode-capped k=2 local revocation for TraceGate."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from .models import Predicate, RecoverySpan, TraceGateRecord


class TraceGateStore:
    """Stores TraceGate records separately from Obelisk's index DB to avoid writer-lease contention."""

    def __init__(self, db_path: str | Path, revoke_threshold_k: int = 2) -> None:
        self.db_path = Path(db_path)
        self.revoke_threshold_k = revoke_threshold_k
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS tracegate_records (
                    record_id TEXT PRIMARY KEY,
                    provenance_session_id TEXT NOT NULL,
                    provenance_commit TEXT,
                    error_class TEXT NOT NULL,
                    cmd_family TEXT NOT NULL,
                    target_scope TEXT NOT NULL,
                    witness_files_json TEXT NOT NULL,
                    trigger_text TEXT NOT NULL,
                    diagnostic_probes_json TEXT NOT NULL,
                    net_edit_diff TEXT NOT NULL,
                    verification_cmd TEXT NOT NULL,
                    active INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL DEFAULT (datetime('now'))
                );

                CREATE TABLE IF NOT EXISTS tracegate_episodes (
                    record_id TEXT NOT NULL,
                    episode_id TEXT NOT NULL,
                    had_edit INTEGER NOT NULL DEFAULT 0,
                    evaluated INTEGER NOT NULL DEFAULT 0,
                    disconfirmed INTEGER NOT NULL DEFAULT 0,
                    PRIMARY KEY (record_id, episode_id),
                    FOREIGN KEY (record_id) REFERENCES tracegate_records(record_id)
                );
                """
            )

    def upsert_record(self, record: TraceGateRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO tracegate_records (
                    record_id, provenance_session_id, provenance_commit,
                    error_class, cmd_family, target_scope,
                    witness_files_json, trigger_text, diagnostic_probes_json,
                    net_edit_diff, verification_cmd, active
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(record_id) DO UPDATE SET
                    provenance_commit = excluded.provenance_commit,
                    witness_files_json = excluded.witness_files_json,
                    trigger_text = excluded.trigger_text,
                    diagnostic_probes_json = excluded.diagnostic_probes_json,
                    net_edit_diff = excluded.net_edit_diff,
                    verification_cmd = excluded.verification_cmd
                """,
                (
                    record.record_id,
                    record.provenance_session_id,
                    record.provenance_commit,
                    record.predicate.error_class,
                    record.predicate.cmd_family,
                    record.predicate.target_scope,
                    json.dumps(record.witness_files),
                    record.span.trigger,
                    json.dumps(record.span.diagnostic_probes),
                    record.span.net_edit_diff,
                    record.span.verification_cmd,
                    1 if record.active else 0,
                ),
            )

    def list_active_records(self) -> list[TraceGateRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM tracegate_records WHERE active = 1 ORDER BY created_at DESC"
            ).fetchall()
            out: list[TraceGateRecord] = []
            for r in rows:
                ep_rows = conn.execute(
                    "SELECT episode_id FROM tracegate_episodes WHERE record_id = ? AND disconfirmed = 1",
                    (r["record_id"],),
                ).fetchall()
                out.append(
                    TraceGateRecord(
                        record_id=r["record_id"],
                        provenance_session_id=r["provenance_session_id"],
                        provenance_commit=r["provenance_commit"],
                        predicate=Predicate(
                            error_class=r["error_class"],
                            cmd_family=r["cmd_family"],
                            target_scope=r["target_scope"],
                        ),
                        witness_files=json.loads(r["witness_files_json"]),
                        span=RecoverySpan(
                            trigger=r["trigger_text"],
                            diagnostic_probes=json.loads(r["diagnostic_probes_json"]),
                            net_edit_diff=r["net_edit_diff"],
                            verification_cmd=r["verification_cmd"],
                        ),
                        active=bool(r["active"]),
                        disconfirm_episodes=[e["episode_id"] for e in ep_rows],
                    )
                )
            return out

    def mark_episode_injected(self, record_id: str, episode_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO tracegate_episodes (record_id, episode_id, had_edit, evaluated, disconfirmed)
                VALUES (?, ?, 0, 0, 0)
                """,
                (record_id, episode_id),
            )

    def mark_episode_edit(self, record_id: str, episode_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE tracegate_episodes SET had_edit = 1 WHERE record_id = ? AND episode_id = ?",
                (record_id, episode_id),
            )

    def record_cmd_rerun(
        self,
        record_id: str,
        episode_id: str,
        rerun_error_class: str | None,
    ) -> bool:
        """Evaluate first post-edit re-run of cmd_family in an episode.

        Returns True iff the record was revoked (distinct disconfirming episodes >= k).
        Any non-zero failure of cmd_family (rerun_error_class is not None) counts as a
        disconfirmation so error-class-shifting regressions (e.g., KeyError -> AssertionError)
        are also caught and bounded by k=2.
        """
        with self._connect() as conn:
            rec = conn.execute(
                "SELECT error_class, active FROM tracegate_records WHERE record_id = ?",
                (record_id,),
            ).fetchone()
            if not rec or not rec["active"]:
                return False

            ep = conn.execute(
                "SELECT had_edit, evaluated FROM tracegate_episodes WHERE record_id = ? AND episode_id = ?",
                (record_id, episode_id),
            ).fetchone()
            if not ep or not ep["had_edit"] or ep["evaluated"]:
                return False

            disconfirmed = 1 if (rerun_error_class is not None) else 0
            conn.execute(
                """
                UPDATE tracegate_episodes
                SET evaluated = 1, disconfirmed = ?
                WHERE record_id = ? AND episode_id = ?
                """,
                (disconfirmed, record_id, episode_id),
            )

            count = conn.execute(
                "SELECT COUNT(*) AS c FROM tracegate_episodes WHERE record_id = ? AND disconfirmed = 1",
                (record_id,),
            ).fetchone()["c"]

            if count >= self.revoke_threshold_k:
                conn.execute(
                    "UPDATE tracegate_records SET active = 0 WHERE record_id = ?",
                    (record_id,),
                )
                return True
            return False

    def record_episode_outcome(
        self,
        record_id: str,
        episode_id: str,
        *,
        had_edit: bool,
        resolved: bool,
    ) -> bool:
        """Episode-level final-outcome settlement (v0.4).

        An episode disconfirms a record iff the agent actually applied an edit
        (`had_edit=True`) AND failed to resolve the task at episode end (`resolved=False`).
        Intermediate post-edit test failures that eventually resolve (`resolved=True`)
        do NOT penalize the record, eliminating false-positive evictions during normal
        multi-step debugging. Unedited stalls (`had_edit=False`) do not trigger hard
        revocation to avoid credit-assignment false positives on hard/truncated tasks.

        Returns True iff the record was revoked (distinct disconfirming episodes >= k).
        """
        with self._connect() as conn:
            rec = conn.execute(
                "SELECT active FROM tracegate_records WHERE record_id = ?",
                (record_id,),
            ).fetchone()
            if not rec or not rec["active"]:
                return False

            ep = conn.execute(
                "SELECT evaluated FROM tracegate_episodes WHERE record_id = ? AND episode_id = ?",
                (record_id, episode_id),
            ).fetchone()
            if not ep or ep["evaluated"]:
                return False

            disconfirmed = 1 if (had_edit and not resolved) else 0
            conn.execute(
                """
                UPDATE tracegate_episodes
                SET had_edit = ?, evaluated = 1, disconfirmed = ?
                WHERE record_id = ? AND episode_id = ?
                """,
                (1 if had_edit else 0, disconfirmed, record_id, episode_id),
            )

            count = conn.execute(
                "SELECT COUNT(*) AS c FROM tracegate_episodes WHERE record_id = ? AND disconfirmed = 1",
                (record_id,),
            ).fetchone()["c"]

            if count >= self.revoke_threshold_k:
                conn.execute(
                    "UPDATE tracegate_records SET active = 0 WHERE record_id = ?",
                    (record_id,),
                )
                return True
            return False
