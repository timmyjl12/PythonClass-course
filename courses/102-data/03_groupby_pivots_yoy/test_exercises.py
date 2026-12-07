"""Grader for 102.03 (uses the committed tiny dataset so it runs in a second)."""

import math

import pandas as pd
import pytest

from pyclass import data


@pytest.fixture(scope="module")
def orders():
    return data.load("orders")


@pytest.fixture(scope="module")
def monthly_expected(orders):
    done = orders[orders["status"] == "completed"]
    return done.set_index("order_date")["net_sales"].resample("MS").sum()


def test_sales_by_category(ex):
    items, products = data.load("order_items"), data.load("products")
    got = ex.sales_by_category(items, products)
    assert isinstance(got, pd.Series), "return a pandas Series"
    assert got.name == "net_amount", "name the sales Series net_amount"
    assert got.is_monotonic_decreasing, "sort largest first"
    category_by_product = products.set_index("product_id")["category"]
    categories = items["product_id"].map(category_by_product)
    expected = items["net_amount"].groupby(categories).sum().round(2)
    pd.testing.assert_series_equal(
        got.sort_index(),
        expected.sort_index(),
        check_names=False,
        check_dtype=False,
        rtol=0,
        atol=0.005,
        obj="net sales totals by category",
    )


def test_sales_by_category__unequal_totals(ex):
    # Dividing the grand total evenly across categories gives 30 and 30, not 52 and 8.
    items = pd.DataFrame({"product_id": ["A", "B", "A", "C"], "net_amount": [20, 8, 5, 27]})
    products = pd.DataFrame(
        {"product_id": ["C", "A", "B"], "category": ["Home", "Home", "Outdoor"]}
    )
    got = ex.sales_by_category(items, products)
    assert list(got.index) == ["Home", "Outdoor"], "sum by category and sort largest first"
    assert got.tolist() == pytest.approx([52, 8]), "each category gets only its own sales"


def test_monthly_sales(ex, orders, monthly_expected):
    got = ex.monthly_sales(orders)
    assert got.name == "net_sales"
    assert len(got) == len(monthly_expected), (
        "one row per month (use resample so no month is skipped)"
    )
    pd.testing.assert_series_equal(
        got.astype(float), monthly_expected.astype(float), check_names=False, check_freq=False
    )


def test_monthly_sales__excludes_cancelled(ex, orders):
    got = ex.monthly_sales(orders)
    cancelled = orders.loc[orders["status"] == "cancelled", "net_sales"].sum()
    assert cancelled > 0
    assert math.isclose(got.sum(), orders["net_sales"].sum() - cancelled, rel_tol=1e-9), (
        "drop cancelled orders"
    )


def test_yoy_growth(ex, monthly_expected):
    got = ex.yoy_growth(monthly_expected)
    assert got.iloc[:12].isna().all(), "the first 12 months have no prior year"
    i = 30
    want = round((monthly_expected.iloc[i] / monthly_expected.iloc[i - 12] - 1) * 100, 1)
    assert got.iloc[i] == pytest.approx(want, abs=0.05)


def test_rolling_mean(ex):
    s = pd.Series([2.0, 4.0, 6.0, 8.0])
    assert ex.rolling_mean(s, 2).tolist() == [2.0, 3.0, 5.0, 7.0]


def test_rolling_mean__no_nan_at_start(ex):
    s = pd.Series([1.0, 1.0, 1.0])
    assert not ex.rolling_mean(s, 3).isna().any(), "use min_periods=1"


def test_ytd_by_year(ex):
    idx = pd.date_range("2024-11-01", periods=4, freq="MS")
    got = ex.ytd_by_year(pd.Series([10.0, 20.0, 5.0, 7.0], index=idx))
    assert got.tolist() == [10.0, 30.0, 5.0, 12.0], "the running total restarts in January"
