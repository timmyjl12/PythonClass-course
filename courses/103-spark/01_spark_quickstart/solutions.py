"""Reference solutions for 103.01 — Spark quickstart."""

from __future__ import annotations

from typing import Any

from pyspark.sql import functions as F


def completed_orders(orders_df: Any) -> Any:
    """Return only completed orders."""
    return orders_df.filter(F.col("status") == "completed")


def sales_by_channel(orders_df: Any) -> Any:
    """Aggregate completed orders by channel, sorted by total_sales desc."""
    return (
        orders_df.filter(F.col("status") == "completed")
        .groupBy("channel")
        .agg(
            F.count("*").alias("order_count"),
            F.round(F.sum("net_sales"), 2).alias("total_sales"),
        )
        .orderBy(F.desc("total_sales"))
    )


def high_value_orders(orders_df: Any, min_total: float) -> int:
    """Count orders with order_total >= min_total."""
    return int(orders_df.filter(F.col("order_total") >= min_total).count())


def top_stores(orders_df: Any, n: int = 3) -> list[tuple[str, float]]:
    """Return top n (store_id, total_sales) tuples for completed orders."""
    rows = (
        orders_df.filter(F.col("status") == "completed")
        .groupBy("store_id")
        .agg(F.round(F.sum("net_sales"), 2).alias("total_sales"))
        .orderBy(F.desc("total_sales"))
        .limit(n)
        .collect()
    )
    return [(row["store_id"], float(row["total_sales"])) for row in rows]
