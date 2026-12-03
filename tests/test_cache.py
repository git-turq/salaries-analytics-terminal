"""Tests for cache.py -- cached_flow_view returns the same object (SPEC §11)."""

from salaries_terminal.cache import cached_flow_view


def test_cache_returns_same_object():
    a = cached_flow_view("BOS", "2023-24", "2025-26", True, "For team")
    b = cached_flow_view("BOS", "2023-24", "2025-26", True, "For team")
    assert a is b


def test_cache_metric():
    a = cached_flow_view("BOS", "2023-24", "2025-26", True, "For team", metric="production")
    b = cached_flow_view("BOS", "2023-24", "2025-26", True, "For team", metric="points")
    assert a is not b