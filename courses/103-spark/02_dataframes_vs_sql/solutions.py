"""Reference solutions for 103.02 — DataFrames vs SQL & schemas."""

from __future__ import annotations

from typing import Any

from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, StringType, StructField, StructType


def channel_summary_df(orders_df: Any) -> Any:
    return (
        orders_df.filter(F.col("status") == "completed")
        .groupBy("channel")
        .agg(
            F.count("*").alias("orders"),
            F.round(F.sum("net_sales"), 2).alias("net_sales"),
        )
        .orderBy(F.desc("net_sales"))
    )


def channel_summary_sql(spark: Any, orders_df: Any) -> Any:
    orders_df.createOrReplaceTempView("orders_tmp")
    return spark.sql(
        """
        SELECT
            channel,
            COUNT(*) AS orders,
            ROUND(SUM(net_sales), 2) AS net_sales
        FROM orders_tmp
        WHERE status = 'completed'
        GROUP BY channel
        ORDER BY net_sales DESC
        """
    )


def build_order_schema() -> StructType:
    return StructType(
        [
            StructField("order_id", StringType(), nullable=False),
            StructField("customer_id", StringType(), nullable=True),
            StructField("channel", StringType(), nullable=True),
            StructField("net_sales", DoubleType(), nullable=True),
        ]
    )


def read_csv_with_schema(spark: Any, path: str, schema: StructType) -> Any:
    return (
        spark.read.schema(schema).option("header", True).option("mode", "DROPMALFORMED").csv(path)
    )
