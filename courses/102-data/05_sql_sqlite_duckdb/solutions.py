"""102.05 · SQL with SQLite & DuckDB — reference solutions."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import duckdb
import pandas as pd


def top_regions_sql() -> str:
    """SQLite query for completed net_sales per region, largest first."""
    return """
    SELECT
        s.region,
        ROUND(SUM(o.net_sales), 2) AS net_sales
    FROM orders AS o
    JOIN stores AS s ON o.store_id = s.store_id
    WHERE o.status = 'completed'
    GROUP BY s.region
    ORDER BY net_sales DESC
    """.strip()


def orders_for_customer(con: sqlite3.Connection, customer_id: str) -> pd.DataFrame:
    """Return all orders for customer_id using a parameterised query."""
    sql = "SELECT * FROM orders WHERE customer_id = ? ORDER BY order_date, order_id"
    return pd.read_sql_query(sql, con, params=(customer_id,))


def monthly_sales_duckdb(parquet_path: str | Path) -> pd.DataFrame:
    """Compute monthly completed net_sales directly from a Parquet file via DuckDB."""
    con = duckdb.connect()
    try:
        return con.execute(
            """
            SELECT
                strftime(CAST(order_date AS DATE), '%Y-%m') AS month,
                ROUND(SUM(net_sales), 2) AS net_sales
            FROM read_parquet(?)
            WHERE status = 'completed'
            GROUP BY month
            ORDER BY month ASC
            """,
            [str(parquet_path)],
        ).df()
    finally:
        con.close()


def rank_products_sql() -> str:
    """SQLite query ranking products by total net_amount within each category."""
    return """
    WITH product_sales AS (
        SELECT
            p.category,
            oi.product_id,
            ROUND(SUM(oi.net_amount), 2) AS total_sales
        FROM order_items AS oi
        JOIN products AS p ON oi.product_id = p.product_id
        GROUP BY p.category, oi.product_id
    )
    SELECT
        category,
        product_id,
        total_sales,
        RANK() OVER (PARTITION BY category ORDER BY total_sales DESC) AS sales_rank
    FROM product_sales
    ORDER BY category, sales_rank, product_id
    """.strip()
