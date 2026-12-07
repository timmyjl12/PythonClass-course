"""Grader for 101.18. Each test is named test_<exercise> or test_<exercise>__<detail>."""

import pandas as pd
import pytest

from pyclass import data


def test_completed_orders(ex):
    orders = data.load("orders")
    got = ex.completed_orders(orders)
    assert isinstance(got, pd.DataFrame)
    assert set(got["status"].unique()) == {"completed"}
    assert len(got) == int((orders["status"] == "completed").sum())


def test_completed_orders__empty_when_none_completed(ex):
    df = pd.DataFrame({"order_id": ["O1"], "status": ["cancelled"]})
    got = ex.completed_orders(df)
    assert len(got) == 0


def test_add_month_column(ex):
    df = pd.DataFrame(
        {
            "order_id": ["O1", "O2", "O3"],
            "order_date": ["2024-01-15", "2024-06-30", "2025-12-03"],
        }
    )
    got = ex.add_month_column(df)
    assert "month" in got.columns
    assert got["month"].tolist() == ["2024-01", "2024-06", "2025-12"]


def test_add_month_column__does_not_mutate(ex):
    orders = data.load("orders").head(5).copy()
    _ = ex.add_month_column(orders)
    assert "month" not in orders.columns, "do not mutate the input DataFrame"


def test_top_customers(ex):
    orders = data.load("orders")
    got = ex.top_customers(orders, 3)
    assert isinstance(got, pd.Series)
    assert len(got) == 3
    assert got.is_monotonic_decreasing
    assert got.index.isna().sum() == 0


def test_top_customers__small_fixture(ex):
    df = pd.DataFrame(
        {
            "customer_id": ["C1", "C2", "C1", None, "C2"],
            "status": ["completed", "completed", "completed", "completed", "cancelled"],
            "net_sales": [10.0, 50.0, 25.0, 100.0, 500.0],
        }
    )
    got = ex.top_customers(df, 2)
    assert list(got.index) == ["C2", "C1"]
    assert got["C2"] == pytest.approx(50.0)
    assert got["C1"] == pytest.approx(35.0)


def test_orders_with_region(ex):
    orders = data.load("orders").head(15).copy()
    stores = data.load("stores")
    expected_map = stores.set_index("store_id")["region"].to_dict()
    unmatched = orders.iloc[[0]].copy()
    unmatched["order_id"] = "O-UNKNOWN"
    unmatched["store_id"] = "S999"
    combined = pd.concat([orders, unmatched], ignore_index=True)

    got = ex.orders_with_region(combined, stores)
    assert len(got) == len(combined)
    assert "region" in got.columns
    by_id = got.set_index("order_id")["region"]
    expected_known = {
        row.order_id: expected_map[row.store_id] for row in orders.itertuples(index=False)
    }
    assert by_id.dropna().to_dict() == expected_known
    assert pd.isna(by_id.loc["O-UNKNOWN"]), "unmatched store_id must produce NaN region"


def test_channel_share(ex):
    orders = data.load("orders")
    got = ex.channel_share(orders)
    assert isinstance(got, pd.Series)
    assert got.sum() == pytest.approx(100.0, abs=0.2)
    assert set(got.index) == set(orders["channel"].unique())


def test_channel_share__simple(ex):
    df = pd.DataFrame({"channel": ["web", "web", "store", "mobile_app"]})
    got = ex.channel_share(df)
    assert got["web"] == 50.0
    assert got["store"] == 25.0
    assert got["mobile_app"] == 25.0
