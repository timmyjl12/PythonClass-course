"""Exercises for 103.01 — Spark quickstart."""

from __future__ import annotations

from typing import Any


def completed_orders(orders_df: Any) -> Any:
    """Return a DataFrame containing only rows where ``status == 'completed'``.

    >>> completed_orders(orders_df).select("status").distinct().collect()
    [Row(status='completed')]
    """
    raise NotImplementedError


def sales_by_channel(orders_df: Any) -> Any:
    """Aggregate completed orders by ``channel``.

    Return a DataFrame with columns:
    - ``channel``
    - ``order_count`` (number of completed orders)
    - ``total_sales`` (sum of ``net_sales``, rounded to 2 decimal places)

    Order the result by ``total_sales`` descending.

    >>> sales_by_channel(orders_df).columns
    ['channel', 'order_count', 'total_sales']
    """
    raise NotImplementedError


def high_value_orders(orders_df: Any, min_total: float) -> int:
    """Return the count of orders where ``order_total >= min_total``.

    >>> high_value_orders(orders_df, 100.0) >= 0
    True
    """
    raise NotImplementedError


def top_stores(orders_df: Any, n: int = 3) -> list[tuple[str, float]]:
    """Return the top ``n`` stores by total ``net_sales`` on completed orders.

    Each element is ``(store_id, total_sales)`` where ``total_sales`` is a
    Python ``float`` rounded to 2 decimal places, sorted descending.

    >>> len(top_stores(orders_df, n=2))
    2
    """
    raise NotImplementedError
