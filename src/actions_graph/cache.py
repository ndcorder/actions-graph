"""SQLite-based cache for GitHub API responses."""

from __future__ import annotations

import sqlite3
import time
from pathlib import Path

from actions_graph.models import ActionRef

DEFAULT_CACHE_DIR = Path.home() / ".cache" / "actions-graph"
DEFAULT_TTL = 86400  # 24 hours


class Cache:
    """SQLite cache for action.yml content keyed on owner/repo@ref."""

    def __init__(self, db_path: Path | None = None, ttl: int = DEFAULT_TTL) -> None:
        if db_path is None:
            DEFAULT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            db_path = DEFAULT_CACHE_DIR / "cache.db"
        self.db_path = db_path
        self.ttl = ttl
        self._conn = sqlite3.connect(str(db_path))
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS action_cache ("
            "  key TEXT PRIMARY KEY,"
            "  content TEXT NOT NULL,"
            "  timestamp REAL NOT NULL"
            ")"
        )
        self._conn.commit()

    def get(self, ref: ActionRef) -> str | None:
        """Get cached content for an action ref, or None if expired/missing."""
        key = str(ref)
        row = self._conn.execute(
            "SELECT content, timestamp FROM action_cache WHERE key = ?", (key,)
        ).fetchone()
        if row is None:
            return None
        content, ts = row
        if time.time() - ts > self.ttl:
            self._conn.execute("DELETE FROM action_cache WHERE key = ?", (key,))
            self._conn.commit()
            return None
        return content

    def put(self, ref: ActionRef, content: str) -> None:
        """Store content in cache."""
        key = str(ref)
        self._conn.execute(
            "INSERT OR REPLACE INTO action_cache (key, content, timestamp) VALUES (?, ?, ?)",
            (key, content, time.time()),
        )
        self._conn.commit()

    def clear(self) -> None:
        """Clear all cached entries."""
        self._conn.execute("DELETE FROM action_cache")
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> Cache:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
