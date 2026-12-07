"""Grader for 102.17 (uses the committed tiny dataset and tmp_path)."""

import math
from pathlib import Path

import pandas as pd
import pytest

from pyclass import data


@pytest.fixture(scope="module")
def orders():
    return data.load("orders")


@pytest.fixture(scope="module")
def items():
    return data.load("order_items")


@pytest.fixture(scope="module")
def products():
    return data.load("products")


def test_build_date_table(ex):
    got = ex.build_date_table("2024-06-29", "2024-07-02", fiscal_start_month=7)
    assert isinstance(got, pd.DataFrame)
    expected_cols = [
        "date",
        "year",
        "month",
        "month_name",
        "quarter",
        "iso_week",
        "is_weekend",
        "fiscal_year",
    ]
    assert list(got.columns) == expected_cols, f"expected columns {expected_cols}"
    assert len(got) == 4, "start and end dates are inclusive"
    # 2024-06-29 is Saturday (weekend), FY2024; 2024-07-01 is Monday, FY2025
    assert bool(got.loc[0, "is_weekend"]) is True
    assert bool(got.loc[2, "is_weekend"]) is False
    assert int(got.loc[0, "fiscal_year"]) == 2024
    assert int(got.loc[2, "fiscal_year"]) == 2025, "with fiscal_start_month=7, July starts FY2025"
    assert got.loc[2, "month_name"] == "July"
    assert int(got.loc[2, "quarter"]) == 3


def test_build_date_table__single_day(ex):
    got = ex.build_date_table("2025-01-01", "2025-01-01")
    assert len(got) == 1
    assert int(got.loc[0, "iso_week"]) == 1


def test_build_date_table__calendar_default(ex):
    got = ex.build_date_table("2024-12-31", "2025-01-01")
    assert list(got["fiscal_year"].astype(int)) == [2024, 2025], (
        "default fiscal year = calendar year"
    )


def test_fact_sales(ex, orders, items):
    got = ex.fact_sales(orders, items)
    assert isinstance(got, pd.DataFrame)
    expected_cols = [
        "order_id",
        "line_no",
        "order_date",
        "store_id",
        "customer_id",
        "product_id",
        "channel",
        "quantity",
        "unit_price",
        "discount_pct",
        "net_amount",
    ]
    assert list(got.columns) == expected_cols
    completed_ids = set(orders.loc[orders["status"] == "completed", "order_id"])
    assert set(got["order_id"]).issubset(completed_ids), "keep only completed orders"
    expected_rows = items["order_id"].isin(completed_ids).sum()
    assert len(got) == expected_rows
    assert math.isclose(
        got["net_amount"].sum(),
        items.loc[items["order_id"].isin(completed_ids), "net_amount"].sum(),
        abs_tol=0.05,
    )


def test_dim_product(ex, products):
    got = ex.dim_product(products)
    assert isinstance(got, pd.DataFrame)
    assert got.columns[0] == "product_key", "product_key must be the first column"
    assert list(got["product_key"]) == list(range(1, len(products) + 1))
    assert got["product_id"].is_monotonic_increasing, "sort by product_id before assigning keys"
    assert len(got) == len(products)


def test_dim_product__does_not_mutate_input(ex, products):
    cols_before = list(products.columns)
    _ = ex.dim_product(products)
    assert list(products.columns) == cols_before


def test_export_star(ex, tmp_path: Path):
    tables = {
        "fact_sales": pd.DataFrame({"order_id": ["O1"], "net_amount": [25.0]}),
        "dim_date": pd.DataFrame({"date": pd.to_datetime(["2025-01-01"]), "year": [2025]}),
    }
    out_dir = tmp_path / "star"
    written = ex.export_star(tables, out_dir)
    assert isinstance(written, list)
    assert len(written) == 2
    assert out_dir.exists()
    for name in tables:
        p = out_dir / f"{name}.parquet"
        assert p.exists(), f"missing {p.name}"
        roundtrip = pd.read_parquet(p)
        assert len(roundtrip) == len(tables[name])
