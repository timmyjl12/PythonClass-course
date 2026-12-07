"""101.15 · Debugging — exercises.

Each exercise shows a buggy function in its docstring. Find the bug and write
the fixed version.

Work in workspace/101.15/exercises.py (created by `uv run course start 101.15`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.15`.
"""

from datetime import date


def average(xs: list[float]) -> float:
    """Return the arithmetic mean of ``xs``, or ``0.0`` if ``xs`` is empty.

    Buggy version (off-by-one error)::

        def average(xs):
            if not xs:
                return 0.0
            return sum(xs) / (len(xs) - 1)

    >>> average([10.0, 20.0, 30.0])
    20.0
    >>> average([])
    0.0
    """
    raise NotImplementedError


def dedupe_keep_order(xs: list[str]) -> list[str]:
    """Return unique items from ``xs`` in the order they first appeared.

    Buggy version (destroys order by converting to a set)::

        def dedupe_keep_order(xs):
            return list(set(xs))

    >>> dedupe_keep_order(["b", "a", "b", "c", "a"])
    ['b', 'a', 'c']
    >>> dedupe_keep_order([])
    []
    """
    raise NotImplementedError


def days_between(d1: date, d2: date) -> int:
    """Return the non-negative number of whole days between ``d1`` and ``d2``.

    Buggy version (used ``.seconds`` instead of ``.days`` and ignored order)::

        def days_between(d1, d2):
            return (d2 - d1).seconds

    >>> days_between(date(2025, 1, 1), date(2025, 1, 10))
    9
    >>> days_between(date(2025, 1, 10), date(2025, 1, 1))
    9
    """
    raise NotImplementedError


def percent_change(old: float, new: float) -> float:
    """Return the percentage change from ``old`` to ``new``, rounded to 2 decimals.

    Formula: ``((new - old) / old) * 100``. Raise ``ValueError`` if ``old == 0``.

    Buggy version (divided by ``new`` instead of ``old``)::

        def percent_change(old, new):
            return round(((new - old) / new) * 100, 2)

    >>> percent_change(100.0, 125.0)
    25.0
    >>> percent_change(200.0, 150.0)
    -25.0
    """
    raise NotImplementedError
