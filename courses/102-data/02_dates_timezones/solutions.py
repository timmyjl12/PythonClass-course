"""102.02 · Dates, time zones & calendars — reference solutions."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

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
    """Return US Black Friday (the day after the 4th Thursday in November)."""
    nov_first = date(year, 11, 1)
    # Thursday is weekday 3 (Monday=0 .. Sunday=6)
    days_to_first_thursday = (3 - nov_first.weekday()) % 7
    fourth_thursday = nov_first + timedelta(days=days_to_first_thursday + 21)
    return fourth_thursday + timedelta(days=1)


def fiscal_year(d: date | pd.Timestamp, start_month: int = 2) -> int:
    """Return the fiscal year number for ``d``."""
    if start_month > 1 and d.month >= start_month:
        return int(d.year) + 1
    return int(d.year)


def to_store_local(ts_utc: datetime | pd.Timestamp, state: str) -> datetime:
    """Convert a UTC timestamp to the local time zone for ``state``."""
    tz = ZoneInfo(STATE_TZ[state])
    dt = ts_utc.to_pydatetime() if isinstance(ts_utc, pd.Timestamp) else ts_utc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt.astimezone(tz)


def business_days_between(a: date | str, b: date | str) -> int:
    """Count weekdays (Mon–Fri) between ``a`` and ``b`` inclusive."""
    start = pd.Timestamp(a)
    end = pd.Timestamp(b)
    if start > end:
        return 0
    return len(pd.bdate_range(start=start, end=end))


def iso_week_label(d: date | pd.Timestamp) -> str:
    """Format ``d`` as ``'YYYY-Www'`` using its ISO calendar year and week."""
    iso = d.isocalendar()
    return f"{iso.year}-W{iso.week:02d}"
