"""Grader for 103.01 — Spark quickstart."""

from __future__ import annotations

import pytest

from pyclass import data


@pytest.fixture(scope="module")
def orders_df(spark):
    return spark.read.csv(
        str(data.path("orders", size="tiny", fmt="csv")), header=True, inferSchema=True
    )


def test_completed_orders(ex, orders_df):
    orders = data.load("orders", size="tiny")
    want = set(orders.loc[orders.status == "completed", "order_id"])
    result = ex.completed_orders(orders_df)
    assert {row.order_id for row in result.select("order_id").collect()} == want, (
        "Keep all completed orders and no others."
    )


def test_completed_orders__excludes_cancelled(ex, spark):
    sample = spark.createDataFrame(
        [("O1", "completed", 50.0), ("O2", "cancelled", 80.0)],
        ["order_id", "status", "net_sales"],
    )
    result = ex.completed_orders(sample)
    assert result.count() == 1
    assert result.collect()[0]["order_id"] == "O1"


def test_sales_by_channel(ex, orders_df):
    orders = data.load("orders", size="tiny")
    expected = (
        orders[orders.status == "completed"]
        .groupby("channel", as_index=False)
        .agg(order_count=("order_id", "size"), total_sales=("net_sales", "sum"))
        .round({"total_sales": 2})
        .sort_values("total_sales", ascending=False)
    )
    result = ex.sales_by_channel(orders_df)
    assert result.columns == ["channel", "order_count", "total_sales"]
    assert [tuple(row) for row in result.collect()] == list(
        expected.itertuples(index=False, name=None)
    ), "Aggregate completed orders only, and sort by total_sales descending."
    assert ex.sales_by_channel(orders_df.limit(0)).collect() == []


def test_high_value_orders(ex, orders_df):
    orders = data.load("orders", size="tiny")
    largest = float(orders.order_total.max())
    count = ex.high_value_orders(orders_df, largest)
    assert isinstance(count, int)
    assert count == (orders.order_total == largest).sum(), "Include orders exactly at the cutoff."
    assert ex.high_value_orders(orders_df, largest + 1) == 0


def test_top_stores(ex, orders_df):
    orders = data.load("orders", size="tiny")
    expected = (
        orders[orders.status == "completed"]
        .groupby("store_id")
        .net_sales.sum()
        .round(2)
        .nlargest(2)
    )
    top2 = ex.top_stores(orders_df, n=2)
    assert top2 == list(expected.items()), (
        "Return the two store IDs with the highest completed sales."
    )
    assert all(isinstance(s, str) and isinstance(v, float) for s, v in top2)
    assert ex.top_stores(orders_df, n=0) == []
