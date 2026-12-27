import os
import sqlite3
from datetime import datetime, timezone

DB = os.getenv("DB_PATH", "database/copilot.db")


def _conn():
    con = sqlite3.connect(DB, timeout=5)
    con.execute(
        "CREATE TABLE IF NOT EXISTS webhook_keys (key TEXT PRIMARY KEY, seen_at TEXT NOT NULL)"
    )
    con.commit()
    return con


def already_seen(key: str) -> bool:
    con = _conn()
    try:
        row = con.execute("SELECT 1 FROM webhook_keys WHERE key=?", (key,)).fetchone()
        return row is not None
    finally:
        con.close()


def mark_seen(key: str) -> None:
    con = _conn()
    try:
        con.execute(
            "INSERT OR IGNORE INTO webhook_keys (key, seen_at) VALUES (?, ?)",
            (key, datetime.now(timezone.utc).isoformat()),
        )
        con.commit()
    finally:
        con.close()


def check_and_mark(key: str) -> bool:
    """Return True when the key is new. False means a replay."""
    if already_seen(key):
        return False
    mark_seen(key)
    return True
