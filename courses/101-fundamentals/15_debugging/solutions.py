"""101.15 · Debugging — reference solutions."""

from datetime import date


def average(xs: list[float]) -> float:
    """Return the arithmetic mean of ``xs``, or ``0.0`` if ``xs`` is empty."""
    if not xs:
        return 0.0
    return sum(xs) / len(xs)


def dedupe_keep_order(xs: list[str]) -> list[str]:
    """Return unique items from ``xs`` while preserving their first-seen order."""
    seen: set[str] = set()
    result: list[str] = []
    for x in xs:
        if x not in seen:
            seen.add(x)
            result.append(x)
    return result


def days_between(d1: date, d2: date) -> int:
    """Return the non-negative number of calendar days between ``d1`` and ``d2``."""
    return abs((d2 - d1).days)


def percent_change(old: float, new: float) -> float:
    """Return the percentage change from ``old`` to ``new``, rounded to 1 decimal."""
    if old == 0:
        return 0.0
    return round((new - old) / old * 100, 1)
