"""Exercises for 103.10 — Capstone: end-to-end medallion pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def run_pipeline(spark: Any, raw_dir: str | Path, out_dir: str | Path) -> dict[str, int]:
    """Run an end-to-end Bronze -> Silver -> Gold medallion pipeline.

    Inputs in ``Path(raw_dir)``: ``orders.csv``, ``order_items.csv``, ``products.csv``, ``stores.csv``.

    Outputs written as Parquet (mode ``overwrite``) under ``Path(out_dir)``:
    - ``bronze/orders``, ``bronze/order_items``, ``bronze/products``, ``bronze/stores`` (raw strings)
    - ``silver/orders``: parsed ``order_date`` (``yyyy-MM-dd``, ``MM/dd/yyyy``, ``dd-MMM-yyyy``),
      cleaned numeric ``order_total`` and ``net_sales``, non-null ``order_id`` and ``order_date``,
      deduplicated on ``order_id``.
    - ``silver/products``: trimmed title-cased ``category``, numeric ``unit_cost``/``list_price``,
      deduplicated on ``product_id``.
    - ``silver/order_items``: integer ``line_no``/``quantity``, double ``unit_price``/``discount_pct``/
      ``net_amount``. Keep lines with non-null keys, positive quantities, a matching cleaned order,
      product and store (with category and region), and non-null ``net_amount``. Accept only one
      line per ``(order_id, line_no)``. Break valid ties by ascending product_id, quantity,
      unit_price, discount_pct, net_amount (nulls first).
    - ``quarantine/order_items``: one row per rejected raw line, with the same typed columns and
      a ``reject_reason``. Use the first applicable reason: ``invalid_key``, ``invalid_quantity``,
      ``unknown_order``, ``unknown_product``, ``unknown_store``, ``invalid_net_amount``,
      ``duplicate_line``. Bronze retains the original values for inspection.
    - ``gold/daily_sales``: accepted lines for completed orders only,
      grouped by ``order_date, region, category`` with ``order_count`` (distinct orders) and
      ``total_sales`` (``round(sum(net_amount), 2)``), ordered by ``order_date, region, category``.

    Returns a dict of row counts with keys:
    ``bronze_orders``, ``bronze_items``, ``silver_orders``, ``silver_items``,
    ``silver_products``, ``rejected_items``, ``gold_daily_sales``. Every Bronze item row
    is either accepted in Silver or counted in ``rejected_items``; non-completed orders
    can have valid Silver items, but contribute no sales to Gold.

    >>> # counts = run_pipeline(spark, raw_dir, out_dir)
    >>> # counts['gold_daily_sales'] > 0
    >>> # True
    """
    raise NotImplementedError


def validate_medallion_outputs(spark: Any, out_dir: str | Path) -> dict[str, bool]:
    """Run quality checks against the Parquet tables written by ``run_pipeline``.

    Return a dict of booleans with keys:
    - ``silver_orders_unique``: no duplicate ``order_id`` in ``silver/orders``
    - ``silver_orders_valid_dates``: no null ``order_date`` in ``silver/orders``
    - ``silver_items_positive_qty``: every row in ``silver/order_items`` has ``quantity > 0``
    - ``gold_non_empty``: ``gold/daily_sales`` has at least one row
    - ``gold_positive_sales``: every row in ``gold/daily_sales`` has ``total_sales > 0``

    >>> # checks = validate_medallion_outputs(spark, out_dir)
    >>> # all(checks.values())
    >>> # True
    """
    raise NotImplementedError
