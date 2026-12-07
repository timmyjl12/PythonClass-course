"""Grader for 102.09 (Statistics & regression)."""

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

from pyclass import data


@pytest.fixture(scope="module")
def orders():
    return data.load("orders")


def test_summary_stats(ex):
    s = pd.Series([10.0, 20.0, 30.0, np.nan])
    got = ex.summary_stats(s)
    assert isinstance(got, dict), "return a dict"
    assert set(got.keys()) == {"count", "mean", "median", "std", "min", "max"}
    assert got["count"] == 3, "drop NaN values before counting"
    assert got["mean"] == pytest.approx(20.0)
    assert got["median"] == pytest.approx(20.0)
    assert got["min"] == pytest.approx(10.0)
    assert got["max"] == pytest.approx(30.0)
    assert got["std"] == pytest.approx(10.0)


def test_correlation(ex, orders):
    r = ex.correlation(orders, "item_count", "order_total")
    assert isinstance(r, float), "return a Python float"
    assert 0.0 < r <= 1.0, "item_count and order_total should be positively correlated"


def test_correlation__perfect_negative(ex):
    df = pd.DataFrame({"a": [1, 2, 3, 4], "b": [8, 6, 4, 2]})
    assert ex.correlation(df, "a", "b") == pytest.approx(-1.0)


def test_permutation_test__clear_difference(ex):
    p = ex.permutation_test([10, 11, 12, 13, 14], [50, 51, 52, 53, 54], n=500, seed=0)
    assert isinstance(p, float)
    assert 0.0 <= p < 0.05, "clearly separated groups should produce a small p-value"


def test_permutation_test__identical_groups(ex):
    p = ex.permutation_test([10, 20, 30, 40], [10, 20, 30, 40], n=200, seed=0)
    assert p == pytest.approx(1.0), (
        "identical groups have observed diff 0 so every permutation is >= 0"
    )


def test_fit_order_model(ex, orders):
    model, mae = ex.fit_order_model(orders)
    assert isinstance(model, LinearRegression), "return a fitted LinearRegression"
    assert hasattr(model, "coef_"), "model must be fitted"
    assert isinstance(mae, float) and mae > 0, "return a positive float MAE on the test set"
    # The recipe is fully deterministic (random_state=42), so the test-set MAE is known exactly.
    done = orders[orders["status"] == "completed"] if "status" in orders else orders
    X = pd.get_dummies(done[["item_count", "channel"]], columns=["channel"])
    y = done["order_total"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    expected = float(mean_absolute_error(y_te, LinearRegression().fit(X_tr, y_tr).predict(X_te)))
    assert mae == pytest.approx(expected, rel=1e-6), (
        "follow the recipe exactly: completed orders, get_dummies on channel, 80/20 split with random_state=42, "
        "and MAE measured on the TEST set"
    )
