"""Grader for 101.13. Each test is named test_<exercise> or test_<exercise>__<detail>."""

import pytest

from pyclass import data


def test_first(ex):
    assert ex.first(["S000", "S001"]) == "S000"
    assert ex.first([0, 3]) == 0, "a first element of zero is not the same as an empty list"
    assert ex.first([]) is None


def test_to_order_row(ex):
    row = data.load("orders", size="tiny").iloc[0].to_dict()
    converted = ex.to_order_row(row)
    assert converted == {"order_id": row["order_id"], "item_count": row["item_count"]}
    assert "store_id" in row, "ignore extra keys in the result without deleting them from the input"


@pytest.mark.parametrize(
    "row",
    [{"item_count": 2}, {"order_id": 1, "item_count": 2}, {"order_id": "O001", "item_count": True}],
)
def test_to_order_row__invalid(ex, row):
    with pytest.raises(ValueError):
        ex.to_order_row(row)


def test_hint_names(ex):
    def example(count: "int", labels: list[str], note) -> bool:
        return bool(labels) and count > 0

    assert ex.hint_names(example) == {"count": "int", "labels": "list[str]", "return": "bool"}


def test_hint_names__no_annotations(ex):
    assert ex.hint_names(lambda count: count) == {}


def test_total_area(ex):
    class Rectangle:
        def area(self) -> float:
            return 6.0

    class Tile:
        def area(self) -> float:
            return 0.25

    assert ex.total_area(iter([Rectangle(), Tile()])) == 6.25
    assert ex.total_area([]) == 0.0
