"""102.05 · SQL with SQLite & DuckDB — exercises.

Work in workspace/102.05/exercises.py, then run `uv run course check 102.05`.
"""

import sqlite3
from pathlib import Path

import pandas as pd


def top_regions_sql() -> str:
    """Return a SQLite SELECT query for total completed ``net_sales`` per ``region``.

    Columns: ``region``, ``net_sales`` (rounded to 2 decimal places), ordered by
    ``net_sales`` descending. Uses tables ``orders`` and ``stores``.

    >>> 'SELECT' in top_regions_sql().upper()
    True
    """
    raise NotImplementedError


def orders_for_customer(con: sqlite3.Connection, customer_id: str) -> pd.DataFrame:
    """Return all rows from ``orders`` for ``customer_id`` using a parameterised query.

    Must NOT interpolate ``customer_id`` into the SQL string (must be safe against SQL injection).
    Order results by ``order_date``, ``order_id``.

    >>> # orders_for_customer(con, 'C0001')
    """
    raise NotImplementedError


def monthly_sales_duckdb(parquet_path: str | Path) -> pd.DataFrame:
    """Query ``parquet_path`` with DuckDB and return monthly completed ``net_sales``.

    Columns: ``month`` (formatted ``'YYYY-MM'``), ``net_sales`` (rounded to 2 dp),
    ordered by ``month`` ascending.

    >>> # monthly_sales_duckdb(path)['month'].iloc[0]
    """
    raise NotImplementedError


def rank_products_sql() -> str:
    """Return a SQLite SELECT query ranking products by total ``net_amount`` within each ``category``.

    Must use a window function (``RANK()`` or ``DENSE_RANK()`` with ``OVER (PARTITION BY ...)``).
    Columns: ``category``, ``product_id``, ``total_sales`` (rounded to 2 dp), ``sales_rank``.
    Uses tables ``order_items`` and ``products``.

    >>> 'OVER' in rank_products_sql().upper()
    True
    """
    raise NotImplementedError
