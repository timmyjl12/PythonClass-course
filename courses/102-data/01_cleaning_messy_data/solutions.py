"""102.01 · Cleaning messy data — reference solutions."""

from __future__ import annotations

import pandas as pd


def parse_money_column(s: pd.Series) -> pd.Series:
    """Convert a Series of currency strings or numbers into float64."""
    cleaned = (
        s.astype("string")
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    return pd.to_numeric(cleaned, errors="coerce").astype("float64")


def parse_mixed_dates(s: pd.Series) -> pd.Series:
    """Parse a Series containing mixed date formats into datetime64[ns]."""
    return pd.to_datetime(s, format="mixed", errors="coerce")


def normalise_emails(s: pd.Series) -> pd.Series:
    """Strip surrounding whitespace and casefold email addresses."""
    return s.astype("string").str.strip().str.casefold()


def drop_exact_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove exact duplicate rows, keeping the first occurrence."""
    return df.drop_duplicates(keep="first").reset_index(drop=True)


def find_orphans(items: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    """Return rows in items whose product_id does not exist in products."""
    mask = ~items["product_id"].isin(products["product_id"])
    return items.loc[mask].copy()


def iqr_outliers(s: pd.Series, factor: float = 1.5) -> pd.Series:
    """Return a boolean Series marking values outside [Q1 - factor*IQR, Q3 + factor*IQR]."""
    numeric = pd.to_numeric(s, errors="coerce")
    q1 = numeric.quantile(0.25)
    q3 = numeric.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - factor * iqr
    upper = q3 + factor * iqr
    return ((numeric < lower) | (numeric > upper)).fillna(False)
