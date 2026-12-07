"""Grader for 101.07. Each test is named test_<exercise> or test_<exercise>__<detail>."""

import pytest


def test_running_totals(ex):
    assert ex.running_totals([10.0, 20.5, 5.0]) == [10.0, 30.5, 35.5]
    assert ex.running_totals([]) == []


def test_first_order_over(ex):
    assert ex.first_order_over([12.0, 55.0, 120.0], 50.0) == 1
    assert ex.first_order_over([10.0, 20.0], 50.0) is None


def test_first_order_over__strictly_greater(ex):
    assert ex.first_order_over([50.0, 50.01], 50.0) == 1, (
        "must be strictly greater than threshold, not equal"
    )


def test_pair_up(ex):
    assert ex.pair_up(["P1", "P2"], ["Mug", "Kettle"]) == {"P1": "Mug", "P2": "Kettle"}
    assert ex.pair_up([], []) == {}


def test_squares_of_evens(ex):
    assert ex.squares_of_evens(6) == [4, 16, 36]
    assert ex.squares_of_evens(1) == []


def test_fizzbuzz_sku(ex):
    assert ex.fizzbuzz_sku(6) == [
        "HG-001",
        "HG-002",
        "HG-BULK",
        "HG-004",
        "HG-VIP",
        "HG-BULK",
    ]
    assert ex.fizzbuzz_sku(15)[-1] == "HG-PROMO"


def test_chunk(ex):
    assert ex.chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    assert ex.chunk([], 3) == []


def test_chunk__invalid_size(ex):
    with pytest.raises(ValueError):
        ex.chunk([1, 2, 3], 0)
