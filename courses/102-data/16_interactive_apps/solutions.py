"""102.16 · Interactive apps — reference solutions."""

from collections.abc import Iterable

import pandas as pd


def filter_orders(
    orders: pd.DataFrame,
    channels: Iterable[str],
    start: str | pd.Timestamp,
    end: str | pd.Timestamp,
) -> pd.DataFrame:
    channel_set = set(channels)
    start_ts = pd.Timestamp(start)
    end_ts = pd.Timestamp(end)
    dates = pd.to_datetime(orders["order_date"])
    mask = (
        (orders["status"] == "completed")
        & (orders["channel"].isin(channel_set))
        & (dates >= start_ts)
        & (dates <= end_ts)
    )
    return orders.loc[mask].copy()


def kpi_cards(df: pd.DataFrame) -> dict[str, int | float]:
    order_count = len(df)
    if order_count == 0:
        return {"orders": 0, "net_sales": 0.0, "avg_order": 0.0}  # no NaN for an empty filter
    net_sales = round(float(df["net_sales"].sum()), 2)
    avg_order = round(float(df["net_sales"].mean()), 2)
    return {"orders": order_count, "net_sales": net_sales, "avg_order": avg_order}


def top_n_table(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    if df.empty or n <= 0:
        return pd.DataFrame(columns=["store_id", "orders", "net_sales"])
    grouped = (
        df.groupby("store_id", as_index=False)
        .agg(orders=("order_id", "count"), net_sales=("net_sales", "sum"))
        .sort_values(["net_sales", "store_id"], ascending=[False, True])
        .head(n)
        .reset_index(drop=True)
    )
    grouped["net_sales"] = grouped["net_sales"].round(2)
    return grouped
