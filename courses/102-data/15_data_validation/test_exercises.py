"""Grader for 102.15 · Data validation."""

import pandas as pd
import pandera.pandas as pa
import pytest
from pydantic import ValidationError

from pyclass import data


def test_OrderIn(ex):
    order = ex.OrderIn(order_id=" O001 ", channel="web", item_count=2, order_total=49.99)
    assert order.order_id == "O001"
    assert order.channel == "web"
    assert order.item_count == 2
    assert order.order_total == pytest.approx(49.99)


def test_OrderIn__rejects_bad_values(ex):
    with pytest.raises(ValidationError):
        ex.OrderIn(order_id="O002", channel="pigeon", item_count=1, order_total=10.0)
    with pytest.raises(ValidationError):
        ex.OrderIn(order_id="O003", channel="web", item_count=1, order_total=-5.0)
    with pytest.raises(ValidationError):
        ex.OrderIn(order_id="   ", channel="web", item_count=1, order_total=10.0)


def test_validate_rows(ex):
    rows = [
        {"order_id": "O1", "channel": "web", "item_count": 2, "order_total": 25.0},
        {"order_id": "O2", "channel": "fax", "item_count": 1, "order_total": 10.0},
        {"order_id": "O3", "channel": "store", "item_count": 0, "order_total": 10.0},
    ]
    valid, errors = ex.validate_rows(rows)
    assert len(valid) == 1
    assert valid[0].order_id == "O1"
    assert [e["index"] for e in errors] == [1, 2]
    assert all("error" in e and e["error"] for e in errors)


def test_orders_schema(ex):
    schema = ex.orders_schema()
    assert isinstance(schema, pa.DataFrameSchema)
    clean = data.load("orders")
    validated = schema.validate(clean)
    assert len(validated) == len(clean)


def test_failure_cases__clean_is_empty(ex):
    clean = data.load("orders")
    got = ex.failure_cases(clean)
    assert isinstance(got, pd.DataFrame)
    assert got.empty, "clean orders should have zero failure cases"


def test_failure_cases__raw_has_failures(ex):
    raw = data.load("orders", variant="raw")
    got = ex.failure_cases(raw)
    assert isinstance(got, pd.DataFrame)
    assert not got.empty, "raw orders contain dirty values that must be reported"
