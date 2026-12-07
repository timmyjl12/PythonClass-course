"""Reference solutions for 103.06 — Performance tuning & query plans."""

from __future__ import annotations

from typing import Any

from pyspark.sql import functions as F


def partition_summary(df: Any) -> dict[str, int | float]:
    partitions = df.rdd.getNumPartitions()
    counts = df.select(F.spark_partition_id().alias("pid")).groupBy("pid").count().collect()
    if not counts:
        return {"partitions": partitions, "min_rows": 0, "max_rows": 0, "skew_ratio": 0.0}
    sizes = [row["count"] for row in counts]
    min_rows = min(sizes)
    max_rows = max(sizes)
    skew_ratio = round(max_rows / max(min_rows, 1), 2)
    return {
        "partitions": partitions,
        "min_rows": min_rows,
        "max_rows": max_rows,
        "skew_ratio": skew_ratio,
    }


def repartition_for_write(df: Any, target_partitions: int, by_col: str | None = None) -> Any:
    if by_col is not None:
        return df.repartition(target_partitions, by_col)
    if target_partitions < df.rdd.getNumPartitions():
        return df.coalesce(target_partitions)
    return df.repartition(target_partitions)


def broadcast_join_sales(orders_df: Any, stores_df: Any) -> Any:
    return (
        orders_df.filter(F.col("status") == "completed")
        .join(F.broadcast(stores_df.select("store_id", "region")), on="store_id", how="inner")
        .groupBy("region")
        .agg(F.round(F.sum("net_sales"), 2).alias("total_sales"))
        .orderBy(F.col("total_sales").desc())
    )


def plan_has_broadcast(df: Any) -> bool:
    plan = df._jdf.queryExecution().executedPlan().toString()
    return "BroadcastHashJoin" in plan or "BroadcastExchange" in plan
