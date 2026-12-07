"""Exercises for 103.07 — Medallion architecture & Lakeflow pipelines."""

from __future__ import annotations

from typing import Any


def clean_orders_silver(raw_orders_df: Any) -> Any:
    """Clean a raw orders DataFrame into a Silver table.

    Steps:
    1. Parse ``order_date`` accepting ``yyyy-MM-dd``, ``MM/dd/yyyy``, and ``dd-MMM-yyyy``.
    2. Strip ``$`` and ``,`` from ``order_total`` and cast both ``order_total`` and ``net_sales`` to double.
    3. Drop rows with null ``order_id`` or null ``order_date``.
    4. Deduplicate on ``order_id``.

    >>> # clean_orders_silver(raw_orders_df).filter('order_date IS NULL').count()
    >>> # 0
    """
    raise NotImplementedError


def clean_products_silver(raw_products_df: Any) -> Any:
    """Clean a raw products DataFrame into a Silver table.

    Steps:
    1. Trim whitespace and apply title case (``initcap``) to ``category``.
    2. Cast ``unit_cost`` and ``list_price`` to double.
    3. Deduplicate on ``product_id``.

    >>> # clean_products_silver(raw_products_df).select('category').distinct().count() >= 1
    >>> # True
    """
    raise NotImplementedError


def build_gold_daily_sales(
    silver_orders_df: Any,
    silver_items_df: Any,
    silver_products_df: Any,
    stores_df: Any,
) -> Any:
    """Aggregate completed sales by ``order_date``, ``region``, and ``category``.

    Filter ``silver_orders_df`` to ``status == 'completed'``, join items on ``order_id``,
    products on ``product_id``, and stores on ``store_id``. Return columns:
    ``order_date``, ``region``, ``category``, ``order_count`` (distinct orders), and
    ``total_sales`` (``round(sum(net_amount), 2)``), ordered by ``order_date, region, category``.

    >>> # build_gold_daily_sales(orders, items, products, stores).columns
    >>> # ['order_date', 'region', 'category', 'order_count', 'total_sales']
    """
    raise NotImplementedError


def check_expectations(df: Any, rules: dict[str, str]) -> dict[str, dict[str, int | bool]]:
    """Evaluate SQL boolean expectations against a Spark DataFrame.

    For each ``rule_name: sql_expr`` in ``rules``, return::

        {"passed": int, "failed": int, "ok": bool}

    Rows where ``sql_expr`` evaluates to ``False`` or ``NULL`` count as failed.
    ``ok`` is ``True`` iff ``failed == 0``.

    >>> # check_expectations(df, {'positive_qty': 'quantity > 0'})
    >>> # {'positive_qty': {'passed': 10, 'failed': 0, 'ok': True}}
    """
    raise NotImplementedError
