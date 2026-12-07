"""Grader for 101.15."""

from datetime import date

import pytest


def test_average(ex):
    assert ex.average([10.0, 20.0, 30.0]) == pytest.approx(20.0)
    assert ex.average([5.0]) == pytest.approx(5.0)


def test_average__empty(ex):
    assert ex.average([]) == 0.0, "empty list should return 0.0"


def test_dedupe_keep_order(ex):
    assert ex.dedupe_keep_order(["a", "b", "a", "c", "b"]) == ["a", "b", "c"]
    assert ex.dedupe_keep_order([]) == []


def test_dedupe_keep_order__order_preserved(ex):
    items = ["z", "a", "m", "a", "z", "b"]
    assert ex.dedupe_keep_order(items) == ["z", "a", "m", "b"], (
        "must keep first-seen order, not alphabetical order"
    )


def test_days_between(ex):
    assert ex.days_between(date(2025, 1, 1), date(2025, 1, 10)) == 9
    assert ex.days_between(date(2025, 1, 10), date(2025, 1, 1)) == 9


def test_days_between__cross_month_and_year(ex):
    assert ex.days_between(date(2024, 12, 25), date(2025, 1, 5)) == 11, (
        "subtracting .day fails across month/year boundaries — use (d2 - d1).days"
    )


def test_percent_change(ex):
    assert ex.percent_change(100.0, 125.0) == pytest.approx(25.0)
    assert ex.percent_change(200.0, 150.0) == pytest.approx(-25.0)


def test_percent_change__zero_old(ex):
    assert ex.percent_change(0.0, 50.0) == 0.0, (
        "when old is 0, return 0.0 instead of dividing by zero"
    )
