"""Grader for 101.09. Each test is named test_<exercise> or test_<exercise>__<detail>."""

import pytest


def test_parse_money(ex):
    assert ex.parse_money("$1,234.50") == 1234.50
    assert ex.parse_money(" 49.99 ") == 49.99
    assert ex.parse_money("0") == 0.0


def test_parse_money__invalid(ex):
    for bad in ["", "   ", "$", "free", "$12.3.4"]:
        with pytest.raises(ValueError):
            ex.parse_money(bad)


def test_safe_divide(ex):
    assert ex.safe_divide(10, 4) == 2.5
    assert ex.safe_divide(10, 0) == 0.0
    assert ex.safe_divide(10, 0, default=-1.0) == -1.0


def test_check_quantity(ex):
    assert ex.check_quantity(1) == 1
    assert ex.check_quantity(5) == 5


def test_check_quantity__invalid(ex):
    assert issubclass(ex.InvalidQuantityError, ValueError)
    for bad in [0, -3, 1.5, "2", True]:
        with pytest.raises(ex.InvalidQuantityError):
            ex.check_quantity(bad)


def test_parse_rows(ex):
    rows = [
        {"order_total": "$10.00", "quantity": 2},
        {"order_total": "bad", "quantity": 1},
        {"order_total": "$25.50", "quantity": -1},
        {"quantity": 3},
    ]
    good, errors = ex.parse_rows(rows)
    assert good == [{"order_total": 10.0, "quantity": 2}]
    assert len(errors) == 3
    assert all(isinstance(e, str) and len(e) > 0 for e in errors)


def test_parse_rows__empty(ex):
    assert ex.parse_rows([]) == ([], [])
