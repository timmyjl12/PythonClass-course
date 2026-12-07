"""102.02 · Dates, time zones & calendars — exercises.

Work in workspace/102.02/exercises.py, then run `uv run course check 102.02`.
"""

from datetime import date, datetime

import pandas as pd

STATE_TZ: dict[str, str] = {
    "NY": "America/New_York",
    "MA": "America/New_York",
    "GA": "America/New_York",
    "FL": "America/New_York",
    "IL": "America/Chicago",
    "TX": "America/Chicago",
    "CO": "America/Denver",
    "WA": "America/Los_Angeles",
    "CA": "America/Los_Angeles",
    "OR": "America/Los_Angeles",
}


def black_friday(year: int) -> date:
    """Return the date of US Black Friday (the day after the 4th Thursday in November).

    >>> black_friday(2024)
    datetime.date(2024, 11, 29)
    """
    raise NotImplementedError


def fiscal_year(d: date | pd.Timestamp, start_month: int = 2) -> int:
    """Return the fiscal year number for ``d`` when the fiscal year starts on ``start_month``.

    For retail (``start_month=2``), Feb 2024–Jan 2025 is fiscal year 2025.
    When ``start_month=1``, the fiscal year equals the calendar year.

    >>> fiscal_year(date(2024, 1, 15), start_month=2)
    2024
    >>> fiscal_year(date(2024, 2, 1), start_month=2)
    2025
    """
    raise NotImplementedError


def to_store_local(ts_utc: datetime | pd.Timestamp, state: str) -> datetime:
    """Convert a UTC timestamp to the local time zone for ``state`` using ``STATE_TZ`` and ``zoneinfo``.

    If ``ts_utc`` is naive, treat it as UTC first. Raise ``KeyError`` for an unknown state.

    >>> from datetime import timezone
    >>> to_store_local(datetime(2024, 7, 1, 16, 0, tzinfo=timezone.utc), 'CA').hour
    9
    """
    raise NotImplementedError


def business_days_between(a: date | str, b: date | str) -> int:
    """Count weekdays (Monday–Friday) between ``a`` and ``b``, inclusive of both endpoints.

    Returns 0 if ``a > b``.

    >>> business_days_between(date(2024, 1, 1), date(2024, 1, 5))
    5
    """
    raise NotImplementedError


def iso_week_label(d: date | pd.Timestamp) -> str:
    """Format ``d`` as an ISO 8601 week label ``'YYYY-Www'`` (two-digit week).

    >>> iso_week_label(date(2024, 2, 1))
    '2024-W05'
    """
    raise NotImplementedError
