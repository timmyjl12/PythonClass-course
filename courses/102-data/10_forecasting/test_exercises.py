"""Grader for 102.10 (Forecasting)."""

import numpy as np
import pandas as pd
import pytest
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from pyclass import data


@pytest.fixture(scope="module")
def monthly_sales():
    orders = data.load("orders")
    done = orders[orders["status"] == "completed"]
    return done.set_index("order_date")["net_sales"].resample("MS").sum()


def test_train_test_split_time(ex, monthly_sales):
    train, test = ex.train_test_split_time(monthly_sales, 12)
    assert len(test) == 12
    assert len(train) == len(monthly_sales) - 12
    assert train.index.max() < test.index.min(), "train must strictly precede test in time"


def test_seasonal_naive(ex):
    tr = pd.Series([10.0, 20.0, 30.0, 40.0])
    got = ex.seasonal_naive(tr, horizon=5, season=2)
    assert isinstance(got, pd.Series)
    assert got.tolist() == [30.0, 40.0, 30.0, 40.0, 30.0]


def test_mape(ex):
    assert ex.mape([100.0, 200.0], [110.0, 180.0]) == pytest.approx(10.0)


def test_mape__ignores_zeros(ex):
    # Only the non-zero actual (100 -> 120 = 20% error) should be counted
    assert ex.mape([0.0, 100.0], [50.0, 120.0]) == pytest.approx(20.0)


def test_make_lag_features(ex):
    s = pd.Series([10, 20, 30, 40, 50])
    got = ex.make_lag_features(s, lags=[1, 2])
    assert isinstance(got, pd.DataFrame)
    assert list(got.columns) == ["y", "lag_1", "lag_2"]
    assert not got.isna().any().any(), "drop rows with NaN lags"
    assert got["y"].tolist() == [30, 40, 50]
    assert got["lag_1"].tolist() == [20, 30, 40]
    assert got["lag_2"].tolist() == [10, 20, 30]


def assert_additive_forecast(ex, train, horizon):
    expected = (
        ExponentialSmoothing(train, trend="add", seasonal="add", seasonal_periods=12)
        .fit()
        .forecast(horizon)
    )
    got = ex.holt_winters_forecast(train, horizon=horizon)
    assert isinstance(got, pd.Series), "return a pandas Series"
    pd.testing.assert_index_equal(got.index, expected.index, check_names=False)
    np.testing.assert_allclose(
        got.to_numpy(),
        expected.to_numpy(),
        rtol=1e-3,
        atol=0.01,
        err_msg="the forecast should follow the fitted additive trend and seasonality",
    )


def test_holt_winters_forecast(ex, monthly_sales):
    assert_additive_forecast(ex, monthly_sales.iloc[:-12], 12)


def test_holt_winters_forecast__seasonal_signal(ex):
    # A flat forecast or a repeat of last year's sales misses the seasonal signal or growth.
    season = np.array([0.0, 15, 4, -18, -7, 9, 28, 12, -3, 5, 23, 42])
    periods = np.arange(36)
    index = pd.date_range("2022-04-01", periods=len(periods), freq="MS")
    train = pd.Series(200 + 2 * periods + season[periods % 12], index=index)
    assert_additive_forecast(ex, train, 7)
