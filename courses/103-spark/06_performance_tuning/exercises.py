"""Exercises for 103.06 — Performance tuning & query plans."""

from __future__ import annotations

from typing import Any


def partition_summary(df: Any) -> dict[str, int | float]:
    """Return partition count and row-distribution stats for a Spark DataFrame.

    Returns a dict with keys:
    - ``partitions``: total number of partitions (``df.rdd.getNumPartitions()``)
    - ``min_rows``: smallest non-empty partition row count (0 if DataFrame is empty)
    - ``max_rows``: largest partition row count (0 if DataFrame is empty)
    - ``skew_ratio``: ``round(max_rows / max(min_rows, 1), 2)`` (0.0 if empty)

    >>> # partition_summary(orders_df)
    >>> # {'partitions': 4, 'min_rows': 95, 'max_rows': 105, 'skew_ratio': 1.11}
    """
    raise NotImplementedError


def repartition_for_write(df: Any, target_partitions: int, by_col: str | None = None) -> Any:
    """Resize a DataFrame's partitions before writing files.

    - If ``by_col`` is given, return ``df.repartition(target_partitions, by_col)``.
    - Otherwise, if ``target_partitions`` is smaller than the current partition count,
      use ``df.coalesce(target_partitions)`` to avoid a full shuffle.
    - Otherwise, return ``df.repartition(target_partitions)``.

    >>> # repartition_for_write(df.repartition(4), 2).rdd.getNumPartitions()
    >>> # 2
    """
    raise NotImplementedError


def broadcast_join_sales(orders_df: Any, stores_df: Any) -> Any:
    """Compute total completed net_sales by store region using a broadcast join.

    Filter ``orders_df`` to ``status == 'completed'``, join with ``F.broadcast(stores_df)``
    on ``store_id``, group by ``region``, and return columns ``region`` and ``total_sales``
    (``round(sum(net_sales), 2)``) ordered by ``total_sales`` descending.

    >>> # broadcast_join_sales(orders_df, stores_df).columns
    >>> # ['region', 'total_sales']
    """
    raise NotImplementedError


def plan_has_broadcast(df: Any) -> bool:
    """Return True if the DataFrame's executed physical plan includes a broadcast join.

    Inspect ``df._jdf.queryExecution().executedPlan().toString()`` for
    ``BroadcastHashJoin`` or ``BroadcastExchange``.

    >>> # plan_has_broadcast(broadcast_join_sales(orders_df, stores_df))
    >>> # True
    """
    raise NotImplementedError
