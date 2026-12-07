"""102.07 · Polars — reference solutions."""

from pathlib import Path

import pandas as pd
import polars as pl


def sales_by_region_pl(orders: pl.DataFrame, stores: pl.DataFrame) -> pl.DataFrame:
    return (
        orders.filter(pl.col("status") == "completed")
        .join(stores.select("store_id", "region"), on="store_id", how="inner")
        .group_by("region")
        .agg(pl.col("net_sales").sum().round(2).alias("net_sales"))
        .sort("net_sales", descending=True)
    )


def add_rank_within_region(df: pl.DataFrame) -> pl.DataFrame:
    return df.with_columns(
        pl.col("net_sales")
        .rank(method="dense", descending=True)
        .over("region")
        .cast(pl.Int64)
        .alias("region_rank")
    )


def lazy_monthly(path: Path | str) -> pl.LazyFrame:
    return (
        pl.scan_parquet(path)
        .filter(pl.col("status") == "completed")
        .with_columns(pl.col("order_date").dt.truncate("1mo").alias("month"))
        .group_by("month")
        .agg(pl.col("net_sales").sum().round(2).alias("net_sales"))
        .sort("month")
    )


def to_pandas_sorted(df: pl.DataFrame, by: str = "net_sales") -> pd.DataFrame:
    return df.sort(by, descending=True).to_pandas()
