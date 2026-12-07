"""Grader for 102.05 — SQL with SQLite & DuckDB."""

import math
import sqlite3

import pandas as pd
import pytest

from pyclass import data


@pytest.fixture(scope="module")
def sqlite_con():
    con = sqlite3.connect(":memory:")
    for name in ("orders", "stores", "order_items", "products"):
        df = data.load(name).copy()
        for col in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[col]):
                df[col] = df[col].dt.strftime("%Y-%m-%d")
        df.to_sql(name, con, index=False, if_exists="replace")
    yield con
    con.close()


def test_top_regions_sql(ex, sqlite_con):
    sql = ex.top_regions_sql()
    assert isinstance(sql, str) and "SELECT" in sql.upper()
    got = pd.read_sql_query(sql, sqlite_con)
    assert list(got.columns) == ["region", "net_sales"]
    assert got["net_sales"].is_monotonic_decreasing, "order by net_sales descending"
    orders = data.load("orders")
    expected_total = orders.loc[orders["status"] == "completed", "net_sales"].sum()
    assert math.isclose(got["net_sales"].sum(), expected_total, abs_tol=0.1)


def test_orders_for_customer(ex, sqlite_con):
    orders = data.load("orders")
    cid = orders["customer_id"].dropna().iloc[0]
    got = ex.orders_for_customer(sqlite_con, cid)
    expected = orders[orders["customer_id"] == cid]
    assert len(got) == len(expected)
    assert (got["customer_id"] == cid).all()


def test_orders_for_customer__injection_safe(ex, sqlite_con):
    got = ex.orders_for_customer(sqlite_con, "' OR '1'='1")
    assert len(got) == 0, "use parameterised queries (? placeholder), never string formatting"


def test_monthly_sales_duckdb(ex, tmp_path):
    orders = data.load("orders")
    pq = tmp_path / "orders.parquet"
    orders.to_parquet(pq, index=False)
    got = ex.monthly_sales_duckdb(pq)
    assert list(got.columns) == ["month", "net_sales"]
    assert got["month"].is_monotonic_increasing, "order by month ascending"
    expected_total = orders.loc[orders["status"] == "completed", "net_sales"].sum()
    assert math.isclose(got["net_sales"].sum(), expected_total, abs_tol=0.1)


def test_monthly_sales_duckdb__one_row_per_month(ex, tmp_path):
    orders = data.load("orders")
    pq = tmp_path / "orders.parquet"
    orders.to_parquet(pq, index=False)
    got = ex.monthly_sales_duckdb(pq)
    months = got["month"].astype(str)
    assert months.str.fullmatch(r"\d{4}-\d{2}").all(), (
        "month must be a 'YYYY-MM' string (strftime('%Y-%m'))"
    )
    assert months.is_unique, "one row per month: group by the month, not the day"
    done = orders[orders["status"] == "completed"]
    expected = done.groupby(done["order_date"].dt.strftime("%Y-%m"))["net_sales"].sum()
    assert len(got) == len(expected)
    got_by_month = dict(zip(months, got["net_sales"], strict=True))
    assert all(math.isclose(got_by_month[m], v, abs_tol=0.02) for m, v in expected.items())


def test_rank_products_sql(ex, sqlite_con):
    sql = ex.rank_products_sql()
    assert "OVER" in sql.upper() and "PARTITION BY" in sql.upper(), (
        "use a window function with OVER (PARTITION BY ...)"
    )
    got = pd.read_sql_query(sql, sqlite_con)
    assert list(got.columns) == ["category", "product_id", "total_sales", "sales_rank"]
    for _, grp in got.groupby("category"):
        assert grp["sales_rank"].min() == 1, "each category must start at rank 1"
        top = grp.loc[grp["sales_rank"] == 1, "total_sales"].iloc[0]
        assert top == grp["total_sales"].max()
