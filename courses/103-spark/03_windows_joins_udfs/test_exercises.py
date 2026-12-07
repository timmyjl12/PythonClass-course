"""Tests for 103.03 — Windows, joins & UDFs."""

from __future__ import annotations

import pytest

from pyclass import data


@pytest.fixture(scope="module")
def orders_df(spark):
    return spark.read.csv(
        str(data.path("orders", size="tiny", fmt="csv")), header=True, inferSchema=True
    )


@pytest.fixture(scope="module")
def stores_df(spark):
    return spark.read.csv(
        str(data.path("stores", size="tiny", fmt="csv")), header=True, inferSchema=True
    )


def test_top_n_per_group(ex, spark):
    df = spark.createDataFrame(
        [
            ("A", 10.0),
            ("A", 30.0),
            ("A", 20.0),
            ("B", 5.0),
            ("B", 15.0),
        ],
        ["grp", "val"],
    )
    res = ex.top_n_per_group(df, "grp", "val", 2)
    rows = [(r["grp"], r["val"], r["rank"]) for r in res.orderBy("grp", "rank").collect()]
    assert rows == [("A", 30.0, 1), ("A", 20.0, 2), ("B", 15.0, 1), ("B", 5.0, 2)]


def test_top_n_per_group__n_exceeds_group_size(ex, spark):
    df = spark.createDataFrame([("X", 100.0)], ["grp", "val"])
    res = ex.top_n_per_group(df, "grp", "val", 5)
    assert res.count() == 1


def test_running_total(ex, spark):
    df = spark.createDataFrame(
        [
            ("A", 1, 10.0),
            ("A", 2, 25.0),
            ("A", 3, 5.0),
            ("B", 1, 100.0),
        ],
        ["grp", "step", "amt"],
    )
    res = ex.running_total(df, "grp", "step", "amt")
    rows = [
        (r["grp"], r["step"], round(r["running_total"], 2))
        for r in res.orderBy("grp", "step").collect()
    ]
    assert rows == [("A", 1, 10.0), ("A", 2, 35.0), ("A", 3, 40.0), ("B", 1, 100.0)]


def test_broadcast_enrich(ex, orders_df, stores_df):
    res = ex.broadcast_enrich(orders_df, stores_df)
    assert "region" in res.columns, "Result should include the 'region' column from stores"
    assert res.count() == orders_df.count(), "Left join should preserve all order rows"


def test_normalize_sales_builtin(ex, spark):
    df = spark.createDataFrame([(1, 10.0), (2, 20.0), (3, 30.0)], ["id", "net_sales"])
    res = ex.normalize_sales_builtin(df, "net_sales")
    assert "z_score" in res.columns
    z_vals = [round(r["z_score"], 4) for r in res.orderBy("id").collect()]
    # population std of [10, 20, 30] is 8.1650, so z = [-1.2247, 0, 1.2247] (sample std would give ±1.0)
    assert z_vals == pytest.approx([-1.2247, 0.0, 1.2247], abs=1e-3), (
        "divide by F.stddev_pop, not stddev_samp"
    )


def test_normalize_sales_builtin__constant_values(ex, spark):
    df = spark.createDataFrame([(1, 50.0), (2, 50.0)], ["id", "net_sales"])
    res = ex.normalize_sales_builtin(df, "net_sales")
    z_vals = [r["z_score"] for r in res.collect()]
    assert z_vals == [0.0, 0.0], "Constant column should produce z_score of 0.0"
