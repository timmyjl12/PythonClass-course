"""101.05 · Dictionaries — reference solutions."""

from typing import Any


def count_by(values: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return counts


def group_orders_by_channel(rows: list[dict[str, Any]]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {}
    for row in rows:
        grouped.setdefault(row["channel"], []).append(row["order_id"])
    return grouped


def merge_prices(base: dict[str, float], overrides: dict[str, float]) -> dict[str, float]:
    return base | overrides


def invert(d: dict[str, str]) -> dict[str, str]:
    return {value: key for key, value in d.items()}


def get_nested(d: dict[str, Any], path: list[str], default: Any = None) -> Any:
    current: Any = d
    for key in path:
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current
