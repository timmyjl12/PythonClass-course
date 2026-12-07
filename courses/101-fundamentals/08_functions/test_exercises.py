"""Grader for 101.08. Each test is named test_<exercise> or test_<exercise>__<detail>."""

import pytest

from pyclass import data


def test_apply_discount(ex):
    assert ex.apply_discount(100.0) == 90.0
    assert ex.apply_discount(49.99, 0.25) == 37.49
    assert ex.apply_discount(50.0, 0.0) == 50.0


def test_apply_discount__invalid(ex):
    with pytest.raises(ValueError):
        ex.apply_discount(-10.0, 0.1)
    with pytest.raises(ValueError):
        ex.apply_discount(10.0, 1.5)
    with pytest.raises(ValueError):
        ex.apply_discount(10.0, -0.1)


def test_top_n(ex):
    rows = [{"name": "a", "v": 10}, {"name": "b", "v": 30}, {"name": "c", "v": 20}]
    assert ex.top_n(rows, key=lambda r: r["v"], n=2) == [
        {"name": "b", "v": 30},
        {"name": "c", "v": 20},
    ]
    assert ex.top_n(rows, key=lambda r: r["v"], n=0) == []


def test_top_n__real_data(ex):
    products = data.load("products")[["product_id", "list_price"]].to_dict("records")
    top3 = ex.top_n(products, key=lambda p: p["list_price"], n=3)
    assert len(top3) == 3
    assert top3[0]["list_price"] >= top3[1]["list_price"] >= top3[2]["list_price"]


def test_make_tax_calculator(ex):
    ma_tax = ex.make_tax_calculator(0.0625)
    ny_tax = ex.make_tax_calculator(0.08)
    assert ma_tax(100.0) == 106.25
    assert ny_tax(50.0) == 54.0


def test_safe_append(ex):
    first = ex.safe_append("a")
    second = ex.safe_append("b")
    assert first == ["a"]
    assert second == ["b"], "calls without `items` must not share a default list"
    existing = ["x"]
    assert ex.safe_append("y", existing) == ["x", "y"]


def test_describe(ex):
    assert ex.describe(1, "mug", channel="web", qty=2) == "1, 'mug', channel='web', qty=2"
    assert ex.describe(b=2, a=1) == "a=1, b=2"
    assert ex.describe() == ""
