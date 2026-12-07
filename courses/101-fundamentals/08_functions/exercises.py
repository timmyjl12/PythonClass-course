"""101.08 · Functions — exercises.

Work in workspace/101.08/exercises.py (created by `uv run course start 101.08`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.08`.
"""

from collections.abc import Callable
from typing import Any


def apply_discount(price: float, pct: float = 0.1) -> float:
    """Return ``price`` reduced by ``pct`` (e.g. 0.1 = 10% off), rounded to 2 dp.

    Raise ``ValueError`` if ``price < 0`` or ``pct`` is outside ``[0, 1]``.

    >>> apply_discount(100.0)
    90.0
    >>> apply_discount(49.99, 0.25)
    37.49
    """
    raise NotImplementedError


def top_n(
    rows: list[dict[str, Any]], key: Callable[[dict[str, Any]], Any], n: int = 3
) -> list[dict[str, Any]]:
    """Return the top ``n`` rows sorted descending by ``key(row)``.

    Do not mutate ``rows``. If ``n <= 0``, return ``[]``.

    >>> top_n([{"id": 1, "v": 10}, {"id": 2, "v": 30}, {"id": 3, "v": 20}], lambda r: r["v"], n=2)
    [{'id': 2, 'v': 30}, {'id': 3, 'v': 20}]
    """
    raise NotImplementedError


def make_tax_calculator(rate: float) -> Callable[[float], float]:
    """Return a function ``calc(amount)`` that returns ``round(amount * (1 + rate), 2)``.

    >>> calc = make_tax_calculator(0.05)
    >>> calc(100.0)
    105.0
    """
    raise NotImplementedError


def safe_append(item: Any, items: list[Any] | None = None) -> list[Any]:
    """Append ``item`` to ``items`` (creating a new list if ``items is None``) and return it.

    >>> safe_append("mug")
    ['mug']
    >>> safe_append("kettle")
    ['kettle']
    """
    raise NotImplementedError


def describe(*args: Any, **kwargs: Any) -> str:
    """Format positional and keyword arguments as ``"args=(...) kwargs={...}"``.

    Keyword pairs are sorted by key and formatted as ``k=v`` joined by ``", "``.

    >>> describe(1, 2, channel="web", store="S001")
    'args=(1, 2) kwargs={channel=web, store=S001}'
    """
    raise NotImplementedError
