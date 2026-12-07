"""Grader for 101.14. Each test is named test_<exercise> or test_<exercise>__<detail>."""

import pytest

from pyclass import data


def test_is_valid_sku(ex):
    for sku in data.load("products", size="tiny")["sku"]:
        assert ex.is_valid_sku(sku) is True, f"{sku} matches the Harbor format"


@pytest.mark.parametrize(
    "sku", ["", "HG-kit-00001", "HG-KIT-0001", "HG-KIT-000０1", "HG-KIT-00001\n"]
)
def test_is_valid_sku__invalid(ex, sku):
    assert ex.is_valid_sku(sku) is False, f"Reject {sku!r}: match the entire string exactly"


def test_apply_promo(ex):
    promos = {"SAVE15": 0.15}
    assert ex.apply_promo(12.99, "SAVE15", promos) == pytest.approx(11.04)
    assert promos == {"SAVE15": 0.15}, "looking up a promo must not change the mapping"


def test_apply_promo__unknown_or_full_discount(ex):
    assert ex.apply_promo(12.99, "free", {"FREE": 1.0}) == 12.99
    assert ex.apply_promo(12.99, "FREE", {"FREE": 1.0}) == 0.0
    assert ex.apply_promo(12.99, "SAVE15", {}) == 12.99


def test_test_cases_for_is_even(ex):
    cases = ex.test_cases_for_is_even()
    assert isinstance(cases, list), "return a list of (number, expected) tuples"
    for pair in cases:
        assert isinstance(pair, tuple) and len(pair) == 2, "each case must be a two-item tuple"
        number, expected = pair
        assert type(number) is int, "inputs must be integers, not booleans"
        assert expected is (number % 2 == 0), f"{number} has the wrong expected boolean"
    assert any(n < 0 for n, _ in cases), "include a negative integer"
    assert any(n == 0 for n, _ in cases), "include zero"
    assert any(n % 2 for n, _ in cases), "include an odd integer"


@pytest.mark.parametrize(
    ("summary", "expected"),
    [
        ("3 passed, 2 failed in 0.1s", 2),
        ("===== 12 failed, 3 passed in 0.25s =====", 12),
        ("3 passed in 0.1s", 0),
        ("20 xfailed, 1 error in 0.1s", 0),
    ],
)
def test_count_failures(ex, summary, expected):
    assert ex.count_failures(summary) == expected
