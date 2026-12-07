"""101.17 · Standard-library tour — exercises.

Work in workspace/101.17/exercises.py (created by `uv run course start 101.17`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.17`.
"""

from enum import StrEnum


class Channel(StrEnum):
    """Sales channels at Harbor Goods.

    Define three members whose values match the dataset:
    - ``WEB = "web"``
    - ``STORE = "store"``
    - ``MOBILE_APP = "mobile_app"``
    """

    pass


def top_products(product_ids: list[str], n: int) -> list[tuple[str, int]]:
    """Return the ``n`` most frequent product IDs as ``(product_id, count)`` tuples.

    Use ``collections.Counter``.

    >>> top_products(["P1", "P2", "P1", "P3", "P1", "P2"], 2)
    [('P1', 3), ('P2', 2)]
    """
    raise NotImplementedError


def batches(ids: list[str], size: int) -> list[list[str]]:
    """Split ``ids`` into chunks of length ``size`` (the last chunk may be shorter).

    Return a list of lists. Raise ``ValueError`` if ``size <= 0``.

    >>> batches(["O1", "O2", "O3", "O4", "O5"], 2)
    [['O1', 'O2'], ['O3', 'O4'], ['O5']]
    """
    raise NotImplementedError


def to_local(ts_utc_iso: str, tz: str) -> str:
    """Convert a UTC ISO-8601 timestamp string to the given IANA timezone.

    Return the local timestamp formatted as ``"YYYY-MM-DD HH:MM TZ"``
    (using ``strftime("%Y-%m-%d %H:%M %Z")``).

    >>> to_local("2024-07-01T15:30:00Z", "America/New_York")
    '2024-07-01 11:30 EDT'
    >>> to_local("2025-01-15T18:30:00+00:00", "America/Chicago")
    '2025-01-15 12:30 CST'
    """
    raise NotImplementedError


def parse_channel(s: str) -> Channel:
    """Parse a channel name (case-insensitive, surrounding spaces ignored) into a ``Channel``.

    Raise ``ValueError`` if it does not match any ``Channel`` member.

    >>> parse_channel(" Web ")
    <Channel.WEB: 'web'>
    >>> parse_channel("MOBILE_APP") == "mobile_app"
    True
    """
    raise NotImplementedError


def consecutive_pairs(xs: list[float]) -> list[tuple[float, float]]:
    """Return overlapping adjacent pairs from ``xs`` using ``itertools.pairwise``.

    >>> consecutive_pairs([10, 20, 35, 30])
    [(10, 20), (20, 35), (35, 30)]
    >>> consecutive_pairs([10])
    []
    """
    raise NotImplementedError
