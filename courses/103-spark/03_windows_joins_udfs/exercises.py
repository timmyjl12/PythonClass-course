"""Exercises for 103.03 — Window functions, joins & UDFs."""

from __future__ import annotations

from typing import Any


def top_n_per_group(df: Any, group_col: str, order_col: str, n: int) -> Any:
    """Return the top ``n`` rows per ``group_col`` ordered by ``order_col`` descending.

    Add a ``rank`` column using ``F.row_number()`` over a window partitioned by
    ``group_col`` and ordered by ``order_col`` descending, then keep rows where
    ``rank <= n``.

    >>> top_n_per_group(df, "channel", "net_sales", 2).columns[-1]
    'rank'
    """
    raise NotImplementedError


def running_total(df: Any, partition_col: str, order_col: str, value_col: str) -> Any:
    """Add a ``running_total`` column with the cumulative sum of ``value_col``.

    Partition by ``partition_col`` and order by ``order_col`` ascending.
    Round ``running_total`` to 2 decimal places.

    >>> "running_total" in running_total(df, "store_id", "order_id", "net_sales").columns
    True
    """
    raise NotImplementedError


def broadcast_enrich(orders_df: Any, stores_df: Any) -> Any:
    """Left-join ``orders_df`` with ``stores_df``'s ``store_id`` and ``region`` using broadcast.

    Use ``F.broadcast(stores_df.select("store_id", "region"))`` on ``"store_id"``.

    >>> "region" in broadcast_enrich(orders_df, stores_df).columns
    True
    """
    raise NotImplementedError


def normalize_sales_builtin(df: Any, col_name: str = "net_sales") -> Any:
    """Add a ``z_score`` column: ``(col - mean) / std`` using built-in Spark functions.

    Use population standard deviation (``F.stddev_pop``). If ``std`` is ``0`` or
    ``None``, set ``z_score`` to ``0.0``.

    >>> "z_score" in normalize_sales_builtin(df).columns
    True
    """
    raise NotImplementedError
