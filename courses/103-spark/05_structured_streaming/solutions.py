"""Reference solutions for 103.05 — Structured Streaming."""

from __future__ import annotations

from typing import Any

from pyspark.sql import functions as F
from pyspark.sql.types import StringType, StructField, StructType


def event_schema() -> StructType:
    """Return the explicit ``StructType`` schema for Harbor ``web_events`` JSONL."""
    return StructType(
        [
            StructField("event_id", StringType(), True),
            StructField("session_id", StringType(), True),
            StructField("event_ts", StringType(), True),
            StructField("ingested_ts", StringType(), True),
            StructField("customer_id", StringType(), True),
            StructField("event_type", StringType(), True),
            StructField("product_id", StringType(), True),
            StructField("page", StringType(), True),
            StructField("device", StringType(), True),
            StructField("referrer", StringType(), True),
        ]
    )


def stream_event_counts(
    spark: Any,
    input_dir: str,
    output_dir: str,
    checkpoint_dir: str,
) -> Any:
    """Stream JSONL events, aggregate hourly counts with a 1-hour watermark, and write Parquet."""
    stream_df = spark.readStream.schema(event_schema()).json(input_dir)
    counts = (
        stream_df.withColumn("event_ts", F.to_timestamp("event_ts"))
        .withWatermark("event_ts", "1 hour")
        .groupBy(F.window("event_ts", "1 hour").alias("w"), "event_type")
        .agg(F.count("*").alias("event_count"))
        .select(
            F.col("w.start").alias("window_start"),
            F.col("w.end").alias("window_end"),
            "event_type",
            "event_count",
        )
    )
    query = (
        counts.writeStream.outputMode("append")
        .format("parquet")
        .option("checkpointLocation", checkpoint_dir)
        .trigger(availableNow=True)
        .start(output_dir)
    )
    query.awaitTermination()
    return spark.read.parquet(output_dir)


def stream_filter_purchases(
    spark: Any,
    input_dir: str,
    output_dir: str,
    checkpoint_dir: str,
) -> Any:
    """Stream JSONL events, keep only ``purchase`` events, and write Parquet."""
    stream_df = spark.readStream.schema(event_schema()).json(input_dir)
    purchases = stream_df.filter(F.col("event_type") == "purchase")
    query = (
        purchases.writeStream.outputMode("append")
        .format("parquet")
        .option("checkpointLocation", checkpoint_dir)
        .trigger(availableNow=True)
        .start(output_dir)
    )
    query.awaitTermination()
    return spark.read.parquet(output_dir)
