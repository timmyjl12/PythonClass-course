"""Grader for 101.17 · Standard-library tour."""

from enum import StrEnum

import pytest

from pyclass import data


def test_top_products(ex):
    assert ex.top_products(["P1", "P2", "P1", "P3", "P1", "P2"], 2) == [
        ("P1", 3),
        ("P2", 2),
    ]


def test_top_products__real_data(ex):
    items = data.load("order_items")
    result = ex.top_products(items["product_id"].tolist(), 3)
    assert len(result) == 3
    assert result[0][1] >= result[1][1] >= result[2][1]


def test_batches(ex):
    assert ex.batches(["A", "B", "C", "D", "E"], 2) == [["A", "B"], ["C", "D"], ["E"]]
    assert ex.batches([], 3) == []


def test_batches__invalid_size(ex):
    with pytest.raises(ValueError):
        ex.batches(["A", "B"], 0)


def test_to_local(ex):
    assert ex.to_local("2024-07-01T15:30:00Z", "America/New_York") == "2024-07-01 11:30 EDT"
    assert ex.to_local("2024-01-15T18:00:00+00:00", "America/Chicago") == "2024-01-15 12:00 CST"


def test_Channel(ex):
    assert issubclass(ex.Channel, StrEnum)
    assert ex.Channel.WEB == "web"
    assert ex.Channel.STORE == "store"
    assert ex.Channel.MOBILE_APP == "mobile_app"


def test_parse_channel(ex):
    assert ex.parse_channel("  WEB ") is ex.Channel.WEB
    assert ex.parse_channel("Store") is ex.Channel.STORE
    assert ex.parse_channel("mobile_app") is ex.Channel.MOBILE_APP


def test_parse_channel__unknown(ex):
    with pytest.raises(ValueError):
        ex.parse_channel("fax")


def test_consecutive_pairs(ex):
    assert ex.consecutive_pairs([10, 20, 35]) == [(10, 20), (20, 35)]
    assert ex.consecutive_pairs([42]) == []
    assert ex.consecutive_pairs([]) == []
