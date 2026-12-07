"""Grader for 102.07 (Polars)."""

import math

import pandas as pd
import polars as pl
import pytest

from pyclass import data


@pytest.fixture(scope="module")
def orders_pl() -> pl.DataFrame:
    return pl.from_pandas(data.load("orders"))


@pytest.fixture(scope="module")
def stores_pl() -> pl.DataFrame:
    return pl.from_pandas(data.load("stores"))


def test_sales_by_region_pl(ex, orders_pl, stores_pl):
    got = ex.sales_by_region_pl(orders_pl, stores_pl)
    assert isinstance(got, pl.DataFrame), "return a polars DataFrame"
    assert got.columns == ["region", "net_sales"]
    sales = got["net_sales"].to_list()
    assert sales == sorted(sales, reverse=True), "sort largest first"
    expected_total = orders_pl.filter(pl.col("status") == "completed")["net_sales"].sum()
    assert math.isclose(sum(sales), expected_total, abs_tol=0.05), (
        "sum of region totals must match total completed net_sales"
    )


def test_sales_by_region_pl__excludes_cancelled(ex):
    orders = pl.DataFrame(
        {
            "store_id": ["S001", "S001"],
            "status": ["completed", "cancelled"],
            "net_sales": [100.0, 999.0],
        }
    )
    stores = pl.DataFrame({"store_id": ["S001"], "region": ["West"]})
    got = ex.sales_by_region_pl(orders, stores)
    assert got["net_sales"].to_list() == [100.0], "exclude non-completed orders"


def test_add_rank_within_region(ex):
    df = pl.DataFrame(
        {
            "region": ["West", "West", "East", "East"],
            "store_id": ["S1", "S2", "S3", "S4"],
            "net_sales": [200.0, 500.0, 100.0, 100.0],
        }
    )
    got = ex.add_rank_within_region(df)
    assert isinstance(got, pl.DataFrame)
    assert "region_rank" in got.columns
    west = dict(
        zip(
            got.filter(pl.col("region") == "West")["store_id"],
            got.filter(pl.col("region") == "West")["region_rank"],
            strict=False,
        )
    )
    assert west == {"S2": 1, "S1": 2}, "highest net_sales in a region gets rank 1"
    east_ranks = got.filter(pl.col("region") == "East")["region_rank"].to_list()
    assert east_ranks == [1, 1], "ties should share rank 1 (dense)"


def test_lazy_monthly(ex, orders_pl, tmp_path):
    pq = tmp_path / "orders.parquet"
    orders_pl.write_parquet(pq)
    lf = ex.lazy_monthly(pq)
    assert isinstance(lf, pl.LazyFrame), "return a pl.LazyFrame without calling .collect()"
    got = lf.collect()
    assert got.columns == ["month", "net_sales"]
    months = got["month"].to_list()
    assert months == sorted(months), "sort by month ascending"
    expected_total = orders_pl.filter(pl.col("status") == "completed")["net_sales"].sum()
    assert math.isclose(got["net_sales"].sum(), expected_total, abs_tol=0.05)
    assert got["month"].n_unique() == got.height, (
        "one row per month: truncate dates to the month before grouping"
    )
    n_months = (
        orders_pl.filter(pl.col("status") == "completed")["order_date"]
        .dt.truncate("1mo")
        .n_unique()
    )
    assert got.height == n_months


def test_to_pandas_sorted(ex):
    df = pl.DataFrame({"region": ["B", "A", "C"], "net_sales": [20.0, 50.0, 10.0]})
    got = ex.to_pandas_sorted(df, "net_sales")
    assert isinstance(got, pd.DataFrame), "return a pandas DataFrame"
    assert got["region"].tolist() == ["A", "B", "C"], "sort descending by column"
    assert got.index.tolist() == [0, 1, 2], "reset index to 0..n-1"
