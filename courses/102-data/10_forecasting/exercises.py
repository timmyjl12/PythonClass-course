"""102.10 · Forecasting — exercises.

Work in workspace/102.10/exercises.py, then run `uv run course check 102.10`.
"""

from collections.abc import Sequence

import pandas as pd


def train_test_split_time(s: pd.Series, test_periods: int) -> tuple[pd.Series, pd.Series]:
    """Split a time-ordered Series into ``(train, test)`` without shuffling.

    ``test`` contains the last ``test_periods`` observations; ``train`` contains all earlier ones.

    >>> s = pd.Series([10, 20, 30, 40, 50])
    >>> tr, te = train_test_split_time(s, 2)
    >>> tr.tolist(), te.tolist()
    ([10, 20, 30], [40, 50])
    """
    raise NotImplementedError


def seasonal_naive(train: pd.Series, horizon: int, season: int = 12) -> pd.Series:
    """Forecast ``horizon`` future periods by repeating the last ``season`` values of ``train``.

    Returns a Series of length ``horizon`` with float values. If ``horizon > season``,
    cycle through the last ``season`` values.

    >>> tr = pd.Series([100.0, 200.0, 150.0, 250.0])
    >>> seasonal_naive(tr, horizon=3, season=2).tolist()
    [150.0, 250.0, 150.0]
    """
    raise NotImplementedError


def mape(actual: Sequence[float] | pd.Series, pred: Sequence[float] | pd.Series) -> float:
    """Mean Absolute Percentage Error in percent (0–100 scale), rounded to 2 dp.

    Ignore positions where ``actual == 0`` to avoid division by zero.

    >>> mape([100.0, 200.0], [110.0, 180.0])
    10.0
    """
    raise NotImplementedError


def make_lag_features(s: pd.Series, lags: Sequence[int]) -> pd.DataFrame:
    """Build a DataFrame of lagged columns ``lag_<k>`` plus the target column ``y``.

    Drop rows that contain NaN due to shifting.

    >>> df = make_lag_features(pd.Series([10, 20, 30, 40]), lags=[1, 2])
    >>> list(df.columns)
    ['y', 'lag_1', 'lag_2']
    >>> df['y'].tolist()
    [30, 40]
    """
    raise NotImplementedError


def holt_winters_forecast(train: pd.Series, horizon: int) -> pd.Series:
    """Fit an additive Holt-Winters ExponentialSmoothing model (seasonal_periods=12) and forecast ``horizon`` steps.

    Use ``statsmodels.tsa.holtwinters.ExponentialSmoothing`` with ``trend='add'``,
    ``seasonal='add'``, ``seasonal_periods=12``.

    >>> # fc = holt_winters_forecast(monthly_train, horizon=12)
    >>> # len(fc) == 12
    """
    raise NotImplementedError
