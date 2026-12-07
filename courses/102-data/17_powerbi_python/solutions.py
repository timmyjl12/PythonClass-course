"""102.17 · Power BI with Python — reference solutions."""

from pathlib import Path

import pandas as pd


def build_date_table(start: str, end: str, fiscal_start_month: int = 1) -> pd.DataFrame:
    dates = pd.date_range(start=start, end=end, freq="D")
    # Months on/after the fiscal start month belong to next year's fiscal year (FY named by end year)
    shift = (dates.month >= fiscal_start_month) if fiscal_start_month > 1 else (dates.month < 0)
    fiscal_year = dates.year + shift.astype(int)
    return pd.DataFrame(
        {
            "date": dates,
            "year": dates.year.astype(int),
            "month": dates.month.astype(int),
            "month_name": dates.strftime("%B"),
            "quarter": dates.quarter.astype(int),
            "iso_week": dates.isocalendar().week.astype(int).to_numpy(),
            "is_weekend": dates.day_of_week >= 5,
            "fiscal_year": fiscal_year.astype(int),
        }
    )


def fact_sales(orders: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    done = orders[orders["status"] == "completed"][
        ["order_id", "order_date", "store_id", "customer_id", "channel"]
    ]
    merged = items.merge(done, on="order_id", how="inner")
    cols = [
        "order_id",
        "line_no",
        "order_date",
        "store_id",
        "customer_id",
        "product_id",
        "channel",
        "quantity",
        "unit_price",
        "discount_pct",
        "net_amount",
    ]
    return merged[cols].reset_index(drop=True)


def dim_product(products: pd.DataFrame) -> pd.DataFrame:
    out = (
        products[
            ["product_id", "sku", "product_name", "category", "subcategory", "brand", "list_price"]
        ]
        .sort_values("product_id")
        .reset_index(drop=True)
    )
    # 1-based surrogate key for star-schema joins
    out.insert(0, "product_key", range(1, len(out) + 1))
    return out


def export_star(tables: dict[str, pd.DataFrame], folder: Path | str) -> list[Path]:
    out_dir = Path(folder)
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, df in tables.items():
        target = out_dir / f"{name}.parquet"  # Parquet keeps dtypes; Power BI reads it natively
        df.to_parquet(target, index=False)
        written.append(target)
    return sorted(written)
