"""Exercises for 103.05 — Structured Streaming."""

from __future__ import annotations

from typing import Any


def event_schema() -> Any:
    """Return a ``StructType`` for Harbor ``web_events`` JSONL records.

    All ten fields should be ``StringType()`` and nullable:
    ``event_id``, ``session_id``, ``event_ts``, ``ingested_ts``,
    ``customer_id``, ``event_type``, ``product_id``, ``page``,
    ``device``, ``referrer``.

    >>> len(event_schema().fields)
    10
    """
    raise NotImplementedError


def stream_event_counts(
    spark: Any,
    input_dir: str,
    output_dir: str,
    checkpoint_dir: str,
) -> Any:
    """Stream JSONL files from ``input_dir`` and write hourly event counts as Parquet.

    Steps:
    1. Read JSON stream with ``event_schema()`` from ``input_dir``.
    2. Cast ``event_ts`` to timestamp with ``F.to_timestamp``.
    3. Apply ``withWatermark('event_ts', '1 hour')``.
    4. Group by ``F.window('event_ts', '1 hour')`` and ``event_type``,
       counting rows as ``event_count``.
    5. Select ``window.start`` as ``window_start``, ``window.end`` as ``window_end``,
       ``event_type``, and ``event_count``.
    6. Write Parquet to ``output_dir`` with ``outputMode('append')``,
       ``checkpointLocation=checkpoint_dir``, and ``trigger(availableNow=True)``.
    7. Wait for the query to finish and return ``spark.read.parquet(output_dir)``.

    >>> set(stream_event_counts(spark, in_d, out_d, chk_d).columns) == {
    ...     'window_start', 'window_end', 'event_type', 'event_count'
    ... }
    True
    """
    raise NotImplementedError


def stream_filter_purchases(
    spark: Any,
    input_dir: str,
    output_dir: str,
    checkpoint_dir: str,
) -> Any:
    """Stream JSONL files from ``input_dir``, keep only ``event_type == 'purchase'``,
    and write Parquet to ``output_dir`` using ``outputMode('append')``,
    ``checkpointLocation=checkpoint_dir``, and ``trigger(availableNow=True)``.

    Return ``spark.read.parquet(output_dir)``.

    >>> stream_filter_purchases(spark, in_d, out_d, chk_d).filter("event_type != 'purchase'").count()
    0
    """
    raise NotImplementedError
