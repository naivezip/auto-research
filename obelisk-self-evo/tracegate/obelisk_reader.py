"""Read-only adapter for Obelisk's canonical SQLite schema (~/.obelisk/obelisk.sqlite)."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from .models import ToolEvent


def _safe_json_loads(raw: str | None) -> dict[str, Any]:
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {"raw": parsed}
    except json.JSONDecodeError:
        return {"raw": raw}


def list_session_ids(
    db_path: str | Path,
    project: str | None = None,
    limit: int = 100,
) -> list[str]:
    """List recent session IDs from an Obelisk SQLite database (read-only)."""
    conn = sqlite3.connect(f"file:{Path(db_path)}?mode=ro", uri=True)
    try:
        cur = conn.cursor()
        if project:
            rows = cur.execute(
                """
                SELECT id FROM sessions
                WHERE project LIKE ?
                ORDER BY started_at DESC
                LIMIT ?
                """,
                (project, limit),
            ).fetchall()
        else:
            rows = cur.execute(
                """
                SELECT id FROM sessions
                ORDER BY started_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [r[0] for r in rows]
    finally:
        conn.close()


def load_session_events(db_path: str | Path, session_id: str) -> list[ToolEvent]:
    """Load ordered tool execution events for a session via Obelisk canonical joins.

    Per Obelisk schema.md:
    - tool_calls and tool_results have no timestamp column; join through messages.
    - Filter COALESCE(m.visibility, 'visible') = 'visible'.
    """
    conn = sqlite3.connect(f"file:{Path(db_path)}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT
                tc.id AS tool_use_id,
                tc.session_id AS session_id,
                m.timestamp AS timestamp,
                tc.name AS name,
                tc.input_json AS input_json,
                COALESCE(tc.file_path, tr.file_path) AS file_path,
                COALESCE(tr.content, '') AS result_content,
                COALESCE(tr.is_error, 0) AS is_error,
                m.cwd AS cwd,
                s.project AS project,
                s.git_branch AS git_branch
            FROM tool_calls tc
            JOIN messages m ON m.uuid = tc.message_uuid
            JOIN sessions s ON s.id = tc.session_id
            LEFT JOIN tool_results tr ON tr.tool_use_id = tc.id
            WHERE tc.session_id = ?
              AND COALESCE(m.visibility, 'visible') = 'visible'
            ORDER BY m.timestamp ASC, tc.rowid ASC
            """,
            (session_id,),
        ).fetchall()

        events: list[ToolEvent] = []
        for row in rows:
            events.append(
                ToolEvent(
                    tool_use_id=row["tool_use_id"],
                    session_id=row["session_id"],
                    timestamp=row["timestamp"] or "",
                    name=row["name"] or "",
                    input_data=_safe_json_loads(row["input_json"]),
                    file_path=row["file_path"],
                    result_content=row["result_content"] or "",
                    is_error=bool(row["is_error"]),
                    cwd=row["cwd"],
                    project=row["project"],
                    git_branch=row["git_branch"],
                )
            )
        return events
    finally:
        conn.close()
