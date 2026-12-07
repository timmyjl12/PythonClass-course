"""Reference solutions for lesson 104.03 — Advanced testing."""

from __future__ import annotations

import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

DEFAULT_FROZEN_TIME = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


def normalise_sku(s: str) -> str:
    """Normalise a Harbor Goods SKU string."""
    cleaned = re.sub(r"[\s_-]+", "-", s.strip().upper()).strip("-")
    if not cleaned:
        raise ValueError("SKU must contain at least one non-separator character")
    return cleaned


class RetryingFetcher:
    """Call `fetch_fn(url)` with deterministic retries."""

    def __init__(self, fetch_fn: Callable[[str], Any], max_attempts: int = 3) -> None:
        if max_attempts < 1:
            raise ValueError("max_attempts must be >= 1")
        self.fetch_fn = fetch_fn
        self.max_attempts = max_attempts

    def get(self, url: str) -> Any:
        for _ in range(self.max_attempts - 1):
            try:
                return self.fetch_fn(url)
            except (ConnectionError, TimeoutError):
                continue
        # Do not catch the last attempt; the caller gets the original error.
        return self.fetch_fn(url)


def freeze_now(
    func: Callable[..., Any],
    at: datetime = DEFAULT_FROZEN_TIME,
) -> Callable[..., Any]:
    """Return a wrapper that adds a fixed `now` keyword argument."""

    def wrapped(*args: Any, **kwargs: Any) -> Any:
        return func(*args, **kwargs, now=at)

    return wrapped
