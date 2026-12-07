"""Exercises for 103.02 — DataFrames vs SQL."""

from __future__ import annotations

from typing import Any


def channel_summary_df(orders_df: Any) -> Any:
    """Summarise completed orders by ``channel`` using the DataFrame API.

    Return a DataFrame with columns ``channel``, ``orders`` (count of rows),
    and ``net_sales`` (sum of ``net_sales`` rounded to 2 decimal places),
    ordered by ``net_sales`` descending.

    >>> channel_summary_df(orders_df).columns
    ['channel', 'orders', 'net_sales']
    """
    raise NotImplementedError


def channel_summary_sql(spark: Any, orders_df: Any) -> Any:
    """Summarise completed orders by ``channel`` using ``spark.sql``.

    Register ``orders_df`` as a temporary view and run a SQL query returning
    the exact same columns and ordering as :func:`channel_summary_df`.

    >>> channel_summary_sql(spark, orders_df).columns
    ['channel', 'orders', 'net_sales']
    """
    raise NotImplementedError


def build_order_schema() -> Any:
    """Return a ``StructType`` for a slim order export.

    Fields in order:
    1. ``order_id`` — ``StringType()``, nullable=False
    2. ``customer_id`` — ``StringType()``, nullable=True
    3. ``channel`` — ``StringType()``, nullable=True
    4. ``net_sales`` — ``DoubleType()``, nullable=True

    >>> [f.name for f in build_order_schema().fields]
    ['order_id', 'customer_id', 'channel', 'net_sales']
    """
    raise NotImplementedError


def read_csv_with_schema(spark: Any, path: str, schema: Any) -> Any:
    """Read a CSV file with ``header=True``, the given ``schema``, and ``mode='DROPMALFORMED'``.

    >>> df = read_csv_with_schema(spark, csv_path, build_order_schema())
    >>> df.schema["net_sales"].dataType.simpleString()
    'double'
    """
    raise NotImplementedError
