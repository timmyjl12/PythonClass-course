"""102.03 · GroupBy, pivots, rolling & year-over-year — exercises.

Work in workspace/102.03/exercises.py, then run `uv run course check 102.03`.
Each function receives DataFrames/Series shaped like `pyclass.data.load(...)` output.
"""

import pandas as pd


def sales_by_category(order_items: pd.DataFrame, products: pd.DataFrame) -> pd.Series:
    """Total ``net_amount`` per product ``category``, rounded to 2 dp, largest first.

    Returns a Series indexed by category, named ``net_amount``.
    """
    raise NotImplementedError


def monthly_sales(orders: pd.DataFrame) -> pd.Series:
    """Sum of ``net_sales`` for **completed** orders per calendar month.

    Index: month-start dates (every month from the first to the last order, gaps filled with 0).
    Name: ``net_sales``.
    """
    raise NotImplementedError


def yoy_growth(monthly: pd.Series) -> pd.Series:
    """Year-over-year growth in percent (same month last year), rounded to 1 dp.

    The first 12 months have no prior year and must be NaN.
    """
    raise NotImplementedError


def rolling_mean(series: pd.Series, window: int) -> pd.Series:
    """Trailing rolling mean over ``window`` rows. Early rows use whatever data is available (no NaN)."""
    raise NotImplementedError


def ytd_by_year(monthly: pd.Series) -> pd.Series:
    """Year-to-date running total that restarts every January."""
    raise NotImplementedError
