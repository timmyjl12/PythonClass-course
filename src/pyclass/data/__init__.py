"""Harbor Goods Co. — a fictional retail dataset used throughout the course.

Typical use in a lesson::

    from pyclass import data
    orders = data.load("orders")                      # tiny, clean, pandas
    raw = data.load("customers", variant="raw")      # messy version for cleaning practice
    big = data.load("order_items", size="small")      # generates on first use
    data.path("orders", size="small", fmt="parquet")  # a file path for duckdb/polars/spark

Tables: stores, products, customers, promotions, orders, order_items, returns,
inventory_daily, web_events, sales_targets. See ``data/README.md`` for the data dictionary.
"""

from __future__ import annotations

import os
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Literal

import pandas as pd

from ..paths import data_root
from .schema import DEFAULT_SEED, PRIMARY_KEYS, SIZES, TABLES, text_format

Size = Literal["tiny", "small", "medium", "large"]
Variant = Literal["clean", "raw"]
Format = Literal["csv", "jsonl", "parquet", "xlsx", "sqlite"]

__all__ = ["PRIMARY_KEYS", "TABLES", "describe", "ensure", "generate", "load", "path", "tables"]


def tables() -> list[str]:
    """Names of every table in the dataset."""
    return list(TABLES)


def folder(size: Size = "tiny", variant: Variant = "clean") -> Path:
    return data_root() / size / variant


def path(
    table: str, size: Size = "tiny", variant: Variant = "clean", fmt: Format | None = None
) -> Path:
    """Path to a table file, generating the data first if needed.

    ``fmt=None`` picks the natural text format (CSV, or JSONL for web_events). Large data is Parquet only.
    Parquet tables written in parts are returned as a folder path (DuckDB, Polars and Spark read folders).
    """
    if table not in TABLES:
        raise KeyError(f"Unknown table {table!r}. Choose from: {', '.join(TABLES)}")
    if fmt is None:
        fmt = "parquet" if size == "large" else text_format(table)  # type: ignore[assignment]
    ensure(size, variant, fmts=(fmt,))
    base = folder(size, variant)
    if fmt == "xlsx":
        return base / "harbor_goods.xlsx"
    if fmt == "sqlite":
        return base / "harbor_goods.sqlite"
    if fmt == "parquet" and (base / table).is_dir():
        return base / table
    return base / f"{table}.{fmt}"


def load(table: str, size: Size = "tiny", variant: Variant = "clean") -> pd.DataFrame:
    """Load one table as a pandas DataFrame with sensible dtypes (dates parsed in the clean variant)."""
    p = path(table, size, variant)
    if p.suffix == ".jsonl":
        df = pd.read_json(p, lines=True, dtype=False, convert_dates=False)
    elif p.suffix == ".csv":
        df = pd.read_csv(p, dtype=str, keep_default_na=False, na_values=[""])
    else:
        df = pd.read_parquet(p)
        return df
    return _coerce(df, table) if variant == "clean" else _coerce_raw(df, table)


def _coerce(df: pd.DataFrame, table: str) -> pd.DataFrame:
    for col, kind in TABLES[table].items():
        if col not in df:
            continue
        s = df[col]
        if kind == "int":
            df[col] = pd.to_numeric(s).astype("Int64")
        elif kind == "float":
            df[col] = pd.to_numeric(s).astype("float64")
        elif kind == "bool":
            df[col] = s.map({"true": True, "false": False, True: True, False: False}).astype(
                "boolean"
            )
        elif kind in {"date", "datetime"}:
            df[col] = pd.to_datetime(s)
        else:
            df[col] = s.astype("string")
    return df


def _coerce_raw(df: pd.DataFrame, table: str) -> pd.DataFrame:
    """Raw data stays mostly text, the way a real extract arrives. Only clearly-safe numeric columns are converted."""
    for col, kind in TABLES[table].items():
        if col in df and kind in {"int", "float"}:
            converted = pd.to_numeric(df[col], errors="coerce")
            if converted.notna().sum() == df[col].notna().sum():
                df[col] = converted
    return df


def generate(
    size: Size = "tiny",
    seed: int = DEFAULT_SEED,
    fmts: tuple[str, ...] | None = None,
    out: Path | None = None,
    progress: bool = False,
) -> Path:
    from .build import generate_size

    with _lock(f"{size}-{seed}"):  # never two writers for the same size+seed
        return generate_size(size, seed=seed, fmts=fmts, out=out, progress=progress)


def ensure(
    size: Size = "tiny", variant: Variant = "clean", fmts: tuple[str, ...] = ("csv",)
) -> None:
    """Generate the requested size/format if its files are missing (no-op otherwise)."""
    from .build import is_present

    missing = tuple(f for f in fmts if not is_present(size, variant, f))
    if not missing:
        return
    from .build import generate_size

    with _lock(f"{size}-{DEFAULT_SEED}"):
        # Re-check under the lock: another process may have finished while we waited.
        missing = tuple(f for f in fmts if not is_present(size, variant, f))
        if missing:
            spec = SIZES[size]
            wanted = tuple(sorted(set(missing) | ({"csv"} if spec.text else set())))
            generate_size(size, fmts=wanted)


@contextmanager
def _lock(size: str, timeout: float = 900.0) -> Iterator[None]:
    """A simple cross-process lock file: data/.<size>.lock (stale locks older than `timeout` are broken)."""
    root = data_root()
    root.mkdir(parents=True, exist_ok=True)
    lock = root / f".{size}.lock"
    start = time.monotonic()
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            break
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > timeout:
                    lock.unlink(missing_ok=True)
                    continue
            except FileNotFoundError:
                continue
            if time.monotonic() - start > timeout:
                raise TimeoutError(f"waited {timeout:.0f}s for {lock}") from None
            time.sleep(0.5)
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)


def describe() -> pd.DataFrame:
    """Data dictionary: one row per table column."""
    rows = [(t, c, k, c in PRIMARY_KEYS[t]) for t, cols in TABLES.items() for c, k in cols.items()]
    return pd.DataFrame(rows, columns=["table", "column", "type", "is_key"])
