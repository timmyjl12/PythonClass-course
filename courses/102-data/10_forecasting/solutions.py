"""102.10 · Forecasting — reference solutions."""

from collections.abc import Sequence

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing


def train_test_split_time(s: pd.Series, test_periods: int) -> tuple[pd.Series, pd.Series]:
    if test_periods <= 0:
        return s.copy(), s.iloc[0:0].copy()
    return s.iloc[:-test_periods].copy(), s.iloc[-test_periods:].copy()


def seasonal_naive(train: pd.Series, horizon: int, season: int = 12) -> pd.Series:
    last_season = train.iloc[-season:].to_numpy(dtype=float)
    reps = int(np.ceil(horizon / season))
    vals = np.tile(last_season, reps)[:horizon]
    return pd.Series(vals, dtype=float)


def mape(actual: Sequence[float] | pd.Series, pred: Sequence[float] | pd.Series) -> float:
    a = np.asarray(actual, dtype=float)
    p = np.asarray(pred, dtype=float)
    mask = a != 0
    return round(float(np.mean(np.abs((a[mask] - p[mask]) / a[mask])) * 100.0), 2)


def make_lag_features(s: pd.Series, lags: Sequence[int]) -> pd.DataFrame:
    out = pd.DataFrame({"y": s})
    for lag in lags:
        out[f"lag_{lag}"] = s.shift(lag)
    return out.dropna()


def holt_winters_forecast(train: pd.Series, horizon: int) -> pd.Series:
    model = ExponentialSmoothing(
        train.astype(float),
        trend="add",
        seasonal="add",
        seasonal_periods=12,
        initialization_method="estimated",
    )
    fitted = model.fit(optimized=True)
    return fitted.forecast(horizon)
