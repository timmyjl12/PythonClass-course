"""Grader for 102.16 (uses the committed tiny dataset)."""

import math

import pandas as pd
import pytest

from pyclass import data


@pytest.fixture(scope="module")
def orders():
    return data.load("orders")


def test_filter_orders(ex, orders):
    got = ex.filter_orders(orders, ["web"], "2024-01-01", "2024-12-31")
    assert isinstance(got, pd.DataFrame), "return a DataFrame"
    assert (got["status"] == "completed").all(), "keep only completed orders"
    assert set(got["channel"].unique()).issubset({"web"}), "keep only selected channels"
    dates = pd.to_datetime(got["order_date"])
    assert (dates >= pd.Timestamp("2024-01-01")).all(), "start date is inclusive"
    assert (dates <= pd.Timestamp("2024-12-31")).all(), "end date is inclusive"
    assert len(got) > 0, "tiny dataset has completed web orders in 2024"


def test_filter_orders__empty_channels(ex, orders):
    got = ex.filter_orders(orders, [], "2024-01-01", "2024-12-31")
    assert isinstance(got, pd.DataFrame)
    assert len(got) == 0, "empty channels list should return an empty DataFrame"


def test_filter_orders__does_not_mutate_input(ex, orders):
    before = len(orders)
    _ = ex.filter_orders(orders, ["store"], "2023-01-01", "2023-06-30")
    assert len(orders) == before, "do not mutate the input DataFrame"


def test_kpi_cards(ex, orders):
    sub = orders[(orders["status"] == "completed") & (orders["channel"] == "web")]
    got = ex.kpi_cards(sub)
    assert isinstance(got, dict), "return a dict"
    assert set(got.keys()) == {"orders", "net_sales", "avg_order"}
    assert got["orders"] == len(sub)
    assert math.isclose(got["net_sales"], round(float(sub["net_sales"].sum()), 2), abs_tol=0.01)
    expected_avg = round(float(sub["net_sales"].mean()), 2)
    assert math.isclose(got["avg_order"], expected_avg, abs_tol=0.01)


def test_kpi_cards__empty(ex, orders):
    empty = orders.iloc[0:0]
    got = ex.kpi_cards(empty)
    assert got == {"orders": 0, "net_sales": 0.0, "avg_order": 0.0}, (
        "empty DataFrame should return zeros, not NaN"
    )


def test_top_n_table(ex, orders):
    done = orders[orders["status"] == "completed"]
    got = ex.top_n_table(done, 3)
    assert isinstance(got, pd.DataFrame)
    assert list(got.columns) == ["store_id", "orders", "net_sales"]
    assert len(got) == 3
    assert got["net_sales"].is_monotonic_decreasing, "sort by net_sales descending"
    assert list(got.index) == [0, 1, 2], "reset the index"


def test_top_n_table__n_larger_than_stores(ex, orders):
    done = orders[orders["status"] == "completed"]
    n_stores = done["store_id"].nunique()
    got = ex.top_n_table(done, 50)
    assert len(got) == n_stores
