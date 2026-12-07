"""Grader for lesson 104.03 — Advanced testing."""

from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import Mock, call

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st


def test_normalise_sku(ex):
    assert ex.normalise_sku("  hg_001  ") == "HG-001"
    assert ex.normalise_sku("sku  42_a") == "SKU-42-A"


def test_normalise_sku__empty(ex):
    with pytest.raises(ValueError):
        ex.normalise_sku("   ___  ")


@settings(max_examples=40, derandomize=True, database=None)
@given(st.text(alphabet="abcXYZ012 _-\t\n", max_size=20))
def test_normalise_sku__idempotent(ex, raw):
    once = ex.normalise_sku(f" h_{raw}-9 ")
    assert once.startswith("H-") and once.endswith("-9"), "Keep the non-separator characters"
    assert once == once.upper() and not any(c.isspace() for c in once)
    assert "_" not in once and "--" not in once
    assert ex.normalise_sku(once) == once, "A normalised SKU should not change a second time"


def test_RetryingFetcher__succeeds_after_failures(ex):
    mock_fetch = Mock(side_effect=[TimeoutError("slow"), ConnectionError("offline"), "ok"])
    fetcher = ex.RetryingFetcher(mock_fetch)
    url = "https://example.test/orders"
    assert fetcher.get(url) == "ok"
    assert mock_fetch.call_args_list == [call(url)] * 3, "Retry the same URL, then stop on success"


def test_RetryingFetcher__raises_after_exhaustion(ex):
    mock_fetch = Mock(side_effect=ConnectionError("offline"))
    fetcher = ex.RetryingFetcher(mock_fetch, max_attempts=2)
    with pytest.raises(ConnectionError):
        fetcher.get("https://example.test/orders")
    assert mock_fetch.call_count == 2


def test_RetryingFetcher__no_retry_for_value_error(ex):
    mock_fetch = Mock(side_effect=ValueError("bad request"))
    with pytest.raises(ValueError, match="bad request"):
        ex.RetryingFetcher(mock_fetch).get("bad")
    mock_fetch.assert_called_once_with("bad")


def test_RetryingFetcher__invalid_attempts(ex):
    with pytest.raises(ValueError):
        ex.RetryingFetcher(Mock(), max_attempts=0)


def test_freeze_now__default(ex):
    wrapped = ex.freeze_now(lambda now: now)
    assert wrapped() == datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


def test_freeze_now__custom(ex):
    ts = datetime(2025, 6, 15, 8, 30, tzinfo=UTC)
    wrapped = ex.freeze_now(lambda store, *, now, limit: (store, now, limit), at=ts)
    assert wrapped("S000", limit=2) == ("S000", ts, 2), "Forward the caller's arguments too"
