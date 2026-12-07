"""101.05 · Dictionaries — exercises.

Work in workspace/101.05/exercises.py (created by `uv run course start 101.05`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.05`.
"""

from typing import Any


def count_by(values: list[str]) -> dict[str, int]:
    """Count how many times each value appears in ``values``.

    >>> count_by(["web", "store", "web"])
    {'web': 2, 'store': 1}
    >>> count_by([])
    {}
    """
    raise NotImplementedError


def group_orders_by_channel(rows: list[dict[str, Any]]) -> dict[str, list[str]]:
    """Group ``order_id`` values by ``channel``, preserving the order they appear.

    Each row dict has at least ``"channel"`` and ``"order_id"`` keys.

    >>> group_orders_by_channel([
    ...     {"order_id": "O1", "channel": "web"},
    ...     {"order_id": "O2", "channel": "store"},
    ...     {"order_id": "O3", "channel": "web"},
    ... ])
    {'web': ['O1', 'O3'], 'store': ['O2']}
    """
    raise NotImplementedError


def merge_prices(base: dict[str, float], overrides: dict[str, float]) -> dict[str, float]:
    """Return a NEW dict with ``base`` prices updated by ``overrides``.

    Do not mutate ``base`` or ``overrides``.

    >>> merge_prices({"mug": 14.0, "kettle": 49.0}, {"mug": 12.0, "lid": 5.0})
    {'mug': 12.0, 'kettle': 49.0, 'lid': 5.0}
    """
    raise NotImplementedError


def invert(d: dict[str, str]) -> dict[str, str]:
    """Swap keys and values in ``d`` (assume values are unique).

    >>> invert({"S001": "Boston", "S002": "Seattle"})
    {'Boston': 'S001', 'Seattle': 'S002'}
    """
    raise NotImplementedError


def get_nested(d: dict[str, Any], path: list[str], default: Any = None) -> Any:
    """Follow a list of keys through nested dicts, returning ``default`` if any key is missing.

    >>> get_nested({"a": {"b": {"c": 42}}}, ["a", "b", "c"])
    42
    >>> get_nested({"a": {"b": 1}}, ["a", "x", "c"], default=-1)
    -1
    """
    raise NotImplementedError
