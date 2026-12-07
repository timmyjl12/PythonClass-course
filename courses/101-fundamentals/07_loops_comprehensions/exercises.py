"""101.07 · Loops & comprehensions — exercises.

Work in workspace/101.07/exercises.py (created by `uv run course start 101.07`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.07`.
"""

from typing import Any


def running_totals(xs: list[float]) -> list[float]:
    """Return a list of cumulative sums rounded to 2 decimal places.

    >>> running_totals([10.0, 5.5, 2.25])
    [10.0, 15.5, 17.75]
    >>> running_totals([])
    []
    """
    raise NotImplementedError


def first_order_over(totals: list[float], threshold: float) -> int | None:
    """Return the index of the first total strictly greater than ``threshold``, or ``None``.

    >>> first_order_over([20.0, 55.0, 120.0], 50.0)
    1
    >>> first_order_over([10.0, 20.0], 50.0)
    """
    raise NotImplementedError


def pair_up(ids: list[str], names: list[str]) -> dict[str, str]:
    """Combine parallel ``ids`` and ``names`` lists into a dictionary.

    >>> pair_up(["S001", "S002"], ["Boston", "Seattle"])
    {'S001': 'Boston', 'S002': 'Seattle'}
    """
    raise NotImplementedError


def squares_of_evens(n: int) -> list[int]:
    """Return ``[x * x]`` for every even integer ``x`` from ``0`` to ``n`` inclusive.

    >>> squares_of_evens(6)
    [0, 4, 16, 36]
    >>> squares_of_evens(1)
    [0]
    """
    raise NotImplementedError


def fizzbuzz_sku(n: int) -> list[str]:
    """Return a list of ``n`` SKU labels for ``1..n``.

    - Multiples of 15 -> ``"HARBOR-GOODS"``
    - Multiples of 3  -> ``"HARBOR"``
    - Multiples of 5  -> ``"GOODS"``
    - Otherwise       -> ``f"SKU-{i:03d}"``

    >>> fizzbuzz_sku(5)
    ['SKU-001', 'SKU-002', 'HARBOR', 'SKU-004', 'GOODS']
    """
    raise NotImplementedError


def chunk(items: list[Any], size: int) -> list[list[Any]]:
    """Split ``items`` into consecutive sub-lists of length ``size`` (last may be shorter).

    Raise ``ValueError`` if ``size <= 0``.

    >>> chunk([1, 2, 3, 4, 5], 2)
    [[1, 2], [3, 4], [5]]
    >>> chunk([], 3)
    []
    """
    raise NotImplementedError
