"""Reference solutions for 103.03 — Windows, joins & UDFs."""

from __future__ import annotations

from typing import Any

from pyspark.sql import functions as F
from pyspark.sql.window import Window


def top_n_per_group(df: Any, group_col: str, order_col: str, n: int) -> Any:
    """Return up to ``n`` rows per ``group_col`` ordered by ``order_col`` descending."""
    w = Window.partitionBy(group_col).orderBy(F.desc(order_col))
    return df.withColumn("rank", F.row_number().over(w)).filter(F.col("rank") <= n)


def running_total(df: Any, partition_col: str, order_col: str, value_col: str) -> Any:
    """Add a ``running_total`` column with cumulative sum of ``value_col``."""
    w = (
        Window.partitionBy(partition_col)
        .orderBy(order_col)
        .rowsBetween(Window.unboundedPreceding, Window.currentRow)
    )
    return df.withColumn("running_total", F.round(F.sum(value_col).over(w), 2))


def broadcast_enrich(orders_df: Any, stores_df: Any) -> Any:
    """Left-join ``orders_df`` with broadcast ``stores_df[['store_id', 'region']]``."""
    small_stores = stores_df.select("store_id", "region")
    return orders_df.join(F.broadcast(small_stores), on="store_id", how="left")


def normalize_sales_builtin(df: Any, col_name: str = "net_sales") -> Any:
    """Add a ``z_score`` column ``(col - mean) / std`` using built-in Spark functions."""
    stats = df.agg(
        F.mean(col_name).alias("mean_val"),
        F.stddev_pop(col_name).alias("std_val"),
    ).collect()[0]
    mean_val = stats["mean_val"]
    std_val = stats["std_val"]
    if std_val is None or std_val == 0:
        return df.withColumn("z_score", F.lit(0.0))
    return df.withColumn(
        "z_score",
        F.round((F.col(col_name) - F.lit(mean_val)) / F.lit(std_val), 4),
    )
