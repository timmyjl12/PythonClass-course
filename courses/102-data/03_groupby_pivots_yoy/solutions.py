"""102.03 · GroupBy, pivots, rolling & year-over-year — reference solutions."""

import pandas as pd


def sales_by_category(order_items: pd.DataFrame, products: pd.DataFrame) -> pd.Series:
    joined = order_items.merge(products[["product_id", "category"]], on="product_id", how="left")
    return joined.groupby("category")["net_amount"].sum().round(2).sort_values(ascending=False)


def monthly_sales(orders: pd.DataFrame) -> pd.Series:
    done = orders[orders["status"] == "completed"]
    # resample (not groupby) guarantees one row per month, even for months with no sales
    return done.set_index("order_date")["net_sales"].resample("MS").sum().rename("net_sales")


def yoy_growth(monthly: pd.Series) -> pd.Series:
    return (monthly.pct_change(12) * 100).round(1)


def rolling_mean(series: pd.Series, window: int) -> pd.Series:
    return series.rolling(window, min_periods=1).mean()


def ytd_by_year(monthly: pd.Series) -> pd.Series:
    return monthly.groupby(monthly.index.year).cumsum()
