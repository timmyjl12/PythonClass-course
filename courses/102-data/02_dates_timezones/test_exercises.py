"""Grader for 102.02 — Dates, time zones & calendars."""

from datetime import UTC, date, datetime

import pandas as pd
import pytest


def test_black_friday(ex):
    assert ex.black_friday(2024) == date(2024, 11, 29)
    assert ex.black_friday(2023) == date(2023, 11, 24)
    assert ex.black_friday(2025) == date(2025, 11, 28)


def test_black_friday__always_friday(ex):
    for yr in range(2020, 2027):
        bf = ex.black_friday(yr)
        assert bf.month == 11 and bf.weekday() == 4, f"{yr}: {bf} is not a Friday in Nov"


def test_fiscal_year(ex):
    assert ex.fiscal_year(date(2024, 1, 31), start_month=2) == 2024
    assert ex.fiscal_year(date(2024, 2, 1), start_month=2) == 2025
    assert ex.fiscal_year(pd.Timestamp("2024-12-31"), start_month=2) == 2025


def test_fiscal_year__january_start(ex):
    assert ex.fiscal_year(date(2024, 6, 15), start_month=1) == 2024


def test_to_store_local(ex):
    ts = datetime(2024, 7, 1, 16, 0, tzinfo=UTC)
    la = ex.to_store_local(ts, "CA")
    ny = ex.to_store_local(ts, "NY")
    assert la.hour == 9, "July in CA is PDT (UTC-7)"
    assert ny.hour == 12, "July in NY is EDT (UTC-4)"


def test_to_store_local__naive_and_winter(ex):
    ts_naive = datetime(2024, 1, 15, 18, 0)
    chi = ex.to_store_local(ts_naive, "IL")
    assert chi.hour == 12, "January in IL is CST (UTC-6)"
    with pytest.raises(KeyError):
        ex.to_store_local(ts_naive, "ZZ")


def test_business_days_between(ex):
    # Mon 2024-01-01 to Fri 2024-01-05 -> 5 weekdays
    assert ex.business_days_between(date(2024, 1, 1), date(2024, 1, 5)) == 5
    # Mon 2024-01-01 to Mon 2024-01-08 -> 6 weekdays (skips Sat/Sun)
    assert ex.business_days_between("2024-01-01", "2024-01-08") == 6


def test_business_days_between__reversed_and_weekend(ex):
    assert ex.business_days_between(date(2024, 1, 10), date(2024, 1, 1)) == 0
    # Saturday to Sunday -> 0 business days
    assert ex.business_days_between(date(2024, 1, 6), date(2024, 1, 7)) == 0


def test_iso_week_label(ex):
    assert ex.iso_week_label(date(2024, 2, 1)) == "2024-W05"
    assert ex.iso_week_label(pd.Timestamp("2024-01-01")) == "2024-W01"


def test_iso_week_label__year_boundary(ex):
    # 2024-12-30 is Monday of ISO week 2025-W01
    assert ex.iso_week_label(date(2024, 12, 30)) == "2025-W01"
