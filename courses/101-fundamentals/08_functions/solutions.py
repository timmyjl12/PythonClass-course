"""101.08 · Functions — reference solutions."""

from collections.abc import Callable
from typing import Any


def apply_discount(price: float, pct: float = 0.1) -> float:
    if price < 0:
        raise ValueError("price must be non-negative")
    if not (0.0 <= pct <= 1.0):
        raise ValueError("pct must be between 0.0 and 1.0")
    return round(price * (1 - pct), 2)


def top_n(rows: list[Any], key: Callable[[Any], Any], n: int = 3) -> list[Any]:
    if n <= 0:
        return []
    return sorted(rows, key=key, reverse=True)[:n]


def make_tax_calculator(rate: float) -> Callable[[float], float]:
    def calculate(amount: float) -> float:
        return round(amount * (1 + rate), 2)

    return calculate


def safe_append(item: Any, items: list[Any] | None = None) -> list[Any]:
    if items is None:
        items = []
    items.append(item)
    return items


def describe(*args: Any, **kwargs: Any) -> str:
    parts = [repr(a) for a in args]
    parts.extend(f"{k}={kwargs[k]!r}" for k in sorted(kwargs))
    return ", ".join(parts)
