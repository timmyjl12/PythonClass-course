"""101.09 · Errors & exceptions — exercises.

Work in workspace/101.09/exercises.py (created by `uv run course start 101.09`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.09`.
"""

from typing import Any


class InvalidQuantityError(ValueError):
    """Raised when an order quantity is not a positive integer."""


def parse_money(text: str) -> float:
    """Parse a dollar string like ``"$1,234.50"`` into a float.

    Strip whitespace, an optional leading ``$``, and commas. Raise ``ValueError``
    for empty or non-numeric input.

    >>> parse_money("$1,234.50")
    1234.5
    >>> parse_money(" 49.99 ")
    49.99
    """
    raise NotImplementedError


def safe_divide(a: float, b: float, default: float = 0.0) -> float:
    """Return ``a / b``, or ``default`` if ``b`` is zero.

    >>> safe_divide(10, 4)
    2.5
    >>> safe_divide(10, 0, default=-1.0)
    -1.0
    """
    raise NotImplementedError


def check_quantity(q: int) -> int:
    """Validate that ``q`` is a positive integer (and not a ``bool``).

    Raise ``InvalidQuantityError`` if invalid; otherwise return ``q``.

    >>> check_quantity(3)
    3
    """
    raise NotImplementedError


def parse_rows(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    """Validate a list of raw order dicts, separating good rows from error messages.

    Each row should have ``"order_total"`` (parsed with ``parse_money``) and
    ``"quantity"`` (validated with ``check_quantity``). Return ``(good, errors)`` where:
    - ``good`` is a list of cleaned dicts ``{"order_total": float, "quantity": int}``
    - ``errors`` is a list of non-empty error strings for rows that failed.

    >>> parse_rows([{"order_total": "$10.00", "quantity": 2}, {"order_total": "bad", "quantity": 1}])
    ([{'order_total': 10.0, 'quantity': 2}], ['Row 1: ...'])
    """
    raise NotImplementedError
