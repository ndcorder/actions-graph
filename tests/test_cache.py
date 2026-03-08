"""Tests for SQLite cache."""

from __future__ import annotations

from pathlib import Path

from actions_graph.cache import Cache
from actions_graph.models import ActionRef


class TestCache:
    def test_put_and_get(self, tmp_path: Path):
        ref = ActionRef(owner="actions", repo="checkout", ref="v4")
        with Cache(db_path=tmp_path / "test.db") as cache:
            cache.put(ref, "content: yaml data")
            result = cache.get(ref)
            assert result == "content: yaml data"

    def test_get_missing(self, tmp_path: Path):
        ref = ActionRef(owner="actions", repo="checkout", ref="v4")
        with Cache(db_path=tmp_path / "test.db") as cache:
            assert cache.get(ref) is None

    def test_ttl_expiry(self, tmp_path: Path):
        ref = ActionRef(owner="actions", repo="checkout", ref="v4")
        with Cache(db_path=tmp_path / "test.db", ttl=0) as cache:
            cache.put(ref, "data")
            # TTL=0 means immediately expired
            assert cache.get(ref) is None

    def test_clear(self, tmp_path: Path):
        ref = ActionRef(owner="actions", repo="checkout", ref="v4")
        with Cache(db_path=tmp_path / "test.db") as cache:
            cache.put(ref, "data")
            cache.clear()
            assert cache.get(ref) is None

    def test_overwrite(self, tmp_path: Path):
        ref = ActionRef(owner="actions", repo="checkout", ref="v4")
        with Cache(db_path=tmp_path / "test.db") as cache:
            cache.put(ref, "old")
            cache.put(ref, "new")
            assert cache.get(ref) == "new"
