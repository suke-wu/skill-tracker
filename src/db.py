"""SQLite database operations for skill-tracker."""

import os
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path

HISTORY_DAYS = 90

_SCHEMA = """
CREATE TABLE IF NOT EXISTS skill_calls (
    id INTEGER PRIMARY KEY,
    timestamp TEXT NOT NULL,
    skill_name TEXT NOT NULL,
    skill_type TEXT NOT NULL,
    project_path TEXT NOT NULL,
    project_name TEXT NOT NULL,
    model TEXT DEFAULT '',
    session_id TEXT DEFAULT '',
    tool_input TEXT DEFAULT '',
    success INTEGER DEFAULT 1,
    error_message TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_timestamp ON skill_calls(timestamp);
CREATE INDEX IF NOT EXISTS idx_skill_name ON skill_calls(skill_name);
CREATE INDEX IF NOT EXISTS idx_project_path_timestamp ON skill_calls(project_path, timestamp);
CREATE INDEX IF NOT EXISTS idx_skill_type ON skill_calls(skill_type);
"""

_CLEANUP_SQL = "DELETE FROM skill_calls WHERE timestamp < datetime('now', '-{} days')".format(HISTORY_DAYS)


def get_data_dir():
    if sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path.home() / ".local" / "share"
    return base / "skill-tracker"


def get_db_path():
    return get_data_dir() / "usage.db"


def get_connection():
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript(_SCHEMA)
    return conn


def insert_call(skill_name, skill_type, project_path, project_name,
                model="", session_id="", tool_input="", success=1,
                error_message=""):
    conn = None
    try:
        conn = get_connection()
        conn.execute(
            """INSERT INTO skill_calls
               (timestamp, skill_name, skill_type, project_path, project_name,
                model, session_id, tool_input, success, error_message)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (datetime.utcnow().isoformat(), skill_name, skill_type,
             project_path, project_name, model, session_id,
             tool_input[:500], success, error_message)
        )
        conn.execute(_CLEANUP_SQL)
        conn.commit()
    except Exception:
        pass
    finally:
        if conn:
            conn.close()


def query_stats(filters=None):
    """Generic query with optional filters. Returns list of dicts."""
    conn = None
    try:
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        where, params = _build_where(filters)
        sql = f"SELECT * FROM skill_calls {where} ORDER BY timestamp DESC"
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
    finally:
        if conn:
            conn.close()


def query_aggregate(sql, params=None, filters=None):
    """Run an aggregate query with optional filters."""
    conn = None
    try:
        conn = get_connection()
        where, where_params = _build_where(filters)
        full_sql = sql.replace("{WHERE}", where)
        full_params = (params or []) + where_params
        conn.row_factory = sqlite3.Row
        rows = conn.execute(full_sql, full_params).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
    finally:
        if conn:
            conn.close()


def _build_where(filters=None):
    if not filters:
        return "", []
    clauses = []
    params = []
    if filters.get("project"):
        clauses.append("project_path = ?")
        params.append(filters["project"])
    if filters.get("from_date"):
        clauses.append("timestamp >= ?")
        params.append(filters["from_date"])
    if filters.get("to_date"):
        clauses.append("timestamp <= ?")
        params.append(filters["to_date"] + "T23:59:59")
    if not clauses:
        return "", []
    return "WHERE " + " AND ".join(clauses), params
