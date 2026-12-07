"""Grader for 103.06 — Performance tuning & query plans."""

from __future__ import annotations

from pyclass import data


def test_partition_summary(ex, spark):
    df = spark.range(0, 40).repartition(4)
    summary = ex.partition_summary(df)
    assert summary["partitions"] == 4
    assert summary["min_rows"] > 0
    assert summary["max_rows"] >= summary["min_rows"]
    assert summary["skew_ratio"] >= 1.0


def test_partition_summary__empty(ex, spark):
    df = spark.range(0, 10).filter("id < 0").repartition(2)
    summary = ex.partition_summary(df)
    assert summary == {"partitions": 2, "min_rows": 0, "max_rows": 0, "skew_ratio": 0.0}


def test_repartition_for_write__coalesce_and_repartition(ex, spark):
    df = spark.range(0, 40).repartition(4)
    shrunk = ex.repartition_for_write(df, 2)
    assert shrunk.rdd.getNumPartitions() == 2
    grown = ex.repartition_for_write(shrunk, 3)
    assert grown.rdd.getNumPartitions() == 3


def test_repartition_for_write__by_col(ex, spark):
    df = spark.createDataFrame([(1, "East"), (2, "West"), (3, "East")], ["id", "region"])
    parted = ex.repartition_for_write(df, 2, by_col="region")
    assert parted.rdd.getNumPartitions() == 2


def test_broadcast_join_sales(ex, spark):
    orders_df = spark.read.csv(str(data.path("orders", size="tiny")), header=True, inferSchema=True)
    stores_df = spark.read.csv(str(data.path("stores", size="tiny")), header=True, inferSchema=True)
    result = ex.broadcast_join_sales(orders_df, stores_df)
    assert result.columns == ["region", "total_sales"]
    rows = result.collect()
    assert len(rows) > 0
    totals = [r["total_sales"] for r in rows]
    assert totals == sorted(totals, reverse=True), (
        "Expected regions sorted by total_sales descending"
    )
    assert all(t > 0 for t in totals)


def test_plan_has_broadcast(ex, spark):
    orders_df = spark.read.csv(str(data.path("orders", size="tiny")), header=True, inferSchema=True)
    stores_df = spark.read.csv(str(data.path("stores", size="tiny")), header=True, inferSchema=True)
    joined = ex.broadcast_join_sales(orders_df, stores_df)
    assert ex.plan_has_broadcast(joined) is True
    plain = orders_df.groupBy("status").count()
    assert ex.plan_has_broadcast(plain) is False
