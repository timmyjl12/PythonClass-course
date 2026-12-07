"""Grader for 101.02. Each test is named test_<exercise> or test_<exercise>__<detail>."""

import pytest

from pyclass import data


def test_line_total(ex):
    assert ex.line_total(3, 12.50, 0.10) == 33.75
    assert ex.line_total(3, 19.99, 0.10) == 53.97
    assert ex.line_total(2, 10.0, 0.0) == 20.0


def test_line_total__full_discount(ex):
    assert ex.line_total(5, 12.50, 1.0) == 0.0


def test_line_total__harbor_rows(ex):
    items = data.load("order_items")
    discounted = items[items["discount_pct"] > 0].head(10)
    assert len(discounted) > 0
    for row in discounted.itertuples(index=False):
        assert ex.line_total(
            int(row.quantity), float(row.unit_price), float(row.discount_pct)
        ) == pytest.approx(float(row.net_amount))


def test_split_bill(ex):
    assert ex.split_bill(10.00, 3) == [3.34, 3.33, 3.33]
    assert ex.split_bill(10.00, 4) == [2.50, 2.50, 2.50, 2.50]


def test_split_bill__exact_sum(ex):
    shares = ex.split_bill(100.00, 7)
    assert len(shares) == 7
    assert round(sum(shares), 2) == 100.00, "the shares must sum to the exact total"
    assert shares == [14.29, 14.29, 14.29, 14.29, 14.28, 14.28, 14.28]


def test_celsius_to_fahrenheit(ex):
    assert ex.celsius_to_fahrenheit(0) == 32.0
    assert ex.celsius_to_fahrenheit(100) == 212.0
    assert ex.celsius_to_fahrenheit(-40) == -40.0


def test_format_money(ex):
    assert ex.format_money(1234.5) == "$1,234.50"
    assert ex.format_money(0) == "$0.00"
    assert ex.format_money(999999.99) == "$999,999.99"


def test_format_money__negative(ex):
    assert ex.format_money(-42.5) == "-$42.50", "put the minus sign before the dollar sign"


def test_average_order_value(ex):
    assert ex.average_order_value([10.0, 20.0, 30.0]) == 20.0
    assert ex.average_order_value([10.0, 10.0, 10.01]) == 10.0


def test_average_order_value__empty(ex):
    assert ex.average_order_value([]) == 0.0, (
        "an empty list should return 0.0, not ZeroDivisionError"
    )


def test_average_order_value__real_data(ex):
    orders = data.load("orders")
    totals = orders["order_total"].tolist()
    expected = round(sum(totals) / len(totals), 2)
    assert ex.average_order_value(totals) == pytest.approx(expected)
