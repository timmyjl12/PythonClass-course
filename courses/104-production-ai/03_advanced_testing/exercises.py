"""Exercises for lesson 104.03 — Advanced testing."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

DEFAULT_FROZEN_TIME = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


def normalise_sku(s: str) -> str:
    """Normalise a Harbor Goods product SKU string.

    Rules:
    - Strip leading/trailing whitespace.
    - Convert to uppercase.
    - Replace any run of whitespace or underscores with a single hyphen `-`.
    - Collapse consecutive hyphens and strip leading/trailing hyphens.
    - Raise `ValueError` if the result is empty.

    >>> normalise_sku("  hg_kettle  01 ")
    'HG-KETTLE-01'
    """
    raise NotImplementedError


class RetryingFetcher:
    """Call a fetch function with simple retry logic (no real sleeping).

    >>> fetcher = RetryingFetcher(lambda url: f"ok:{url}", max_attempts=3)
    >>> fetcher.get("https://example.test/orders")
    'ok:https://example.test/orders'
    """

    def __init__(self, fetch_fn: Callable[[str], Any], max_attempts: int = 3) -> None:
        """Store `fetch_fn` and `max_attempts` (must be >= 1, else ValueError)."""
        raise NotImplementedError

    def get(self, url: str) -> Any:
        """Call `fetch_fn(url)` up to `max_attempts` times.

        Retry only `TimeoutError` and `ConnectionError`, re-raising on final failure.
        Do not sleep or make your own network calls.
        """
        raise NotImplementedError


def freeze_now(
    func: Callable[..., Any],
    at: datetime = DEFAULT_FROZEN_TIME,
) -> Callable[..., Any]:
    """Wrap `func` so calling the returned wrapper passes `now=at`.

    Forward any positional or keyword arguments given to the wrapper. Callers do not
    supply a separate `now` argument. Leave the system clock unchanged.

    >>> greet = freeze_now(lambda name, *, now: f"{name}@{now.year}")
    >>> greet("Harbor")
    'Harbor@2026'
    """
    raise NotImplementedError
