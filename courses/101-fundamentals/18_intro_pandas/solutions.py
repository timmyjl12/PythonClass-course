"""101.18 · Intro to pandas — reference solutions."""

import pandas as pd


def completed_orders(orders: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of ``orders`` containing only rows where ``status == 'completed'``."""
    return orders[orders["status"] == "completed"].copy()


def add_month_column(orders: pd.DataFrame) -> pd.DataFrame:
    """Return a NEW DataFrame with a ``month`` column formatted as ``YYYY-MM``."""
    out = orders.copy()
    out["month"] = pd.to_datetime(out["order_date"]).dt.strftime("%Y-%m")
    return out


def top_customers(orders: pd.DataFrame, n: int = 5) -> pd.Series:
    """Return a Series of the top ``n`` customers by total ``net_sales``."""
    if n <= 0:
        return pd.Series(dtype=float, name="net_sales")
    completed = orders[orders["status"] == "completed"].dropna(subset=["customer_id"])
    totals = completed.groupby("customer_id")["net_sales"].sum().round(2)
    return totals.sort_values(ascending=False).head(n)


def orders_with_region(orders: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:
    """Left-join ``orders`` with ``stores[['store_id', 'region']]`` on ``store_id``."""
    return orders.merge(stores[["store_id", "region"]], on="store_id", how="left")


def channel_share(orders: pd.DataFrame) -> pd.Series:
    """Return each channel's percentage share of rows, rounded to 1 decimal place."""
    if orders.empty:
        return pd.Series(dtype=float)
    shares = orders["channel"].value_counts(normalize=True) * 100
    return shares.round(1).sort_values(ascending=False)
