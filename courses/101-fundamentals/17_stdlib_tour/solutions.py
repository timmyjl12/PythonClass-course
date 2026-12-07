"""101.17 · Standard-library tour — reference solutions."""

from collections import Counter
from datetime import datetime
from enum import StrEnum
from itertools import batched, pairwise
from zoneinfo import ZoneInfo


def top_products(product_ids: list[str], n: int) -> list[tuple[str, int]]:
    """Return the ``n`` most frequent product IDs as ``(product_id, count)`` pairs."""
    if n <= 0:
        return []
    return Counter(product_ids).most_common(n)


def batches(ids: list[str], size: int) -> list[list[str]]:
    """Split ``ids`` into consecutive chunks of up to ``size`` items."""
    if size <= 0:
        raise ValueError("size must be positive")
    return [list(chunk) for chunk in batched(ids, size)]


def to_local(ts_utc_iso: str, tz: str) -> str:
    """Convert a UTC ISO-8601 timestamp string into the IANA timezone ``tz``."""
    dt = datetime.fromisoformat(ts_utc_iso)
    return dt.astimezone(ZoneInfo(tz)).strftime("%Y-%m-%d %H:%M %Z")


class Channel(StrEnum):
    """Harbor Goods sales channels."""

    WEB = "web"
    STORE = "store"
    MOBILE_APP = "mobile_app"


def parse_channel(s: str) -> Channel:
    """Parse a channel name (case- and whitespace-insensitive) into a :class:`Channel`."""
    return Channel(s.strip().lower())


def consecutive_pairs(xs: list[int]) -> list[tuple[int, int]]:
    """Return overlapping adjacent pairs from ``xs``."""
    return list(pairwise(xs))
