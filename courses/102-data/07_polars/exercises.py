"""102.07 · Polars — exercises.

Work in workspace/102.07/exercises.py, then run `uv run course check 102.07`.
Each function works with Polars DataFrames or LazyFrames shaped like Harbor Goods tables.
"""

from pathlib import Path

import pandas as pd
import polars as pl


def sales_by_region_pl(orders: pl.DataFrame, stores: pl.DataFrame) -> pl.DataFrame:
    """Total ``net_sales`` per ``region`` for **completed** orders, largest first.

    Join ``orders`` to ``stores`` on ``store_id``, filter ``status == 'completed'``,
    group by ``region``, sum ``net_sales`` rounded to 2 decimal places, and sort
    by ``net_sales`` descending.

    Returns a Polars DataFrame with columns ``['region', 'net_sales']``.

    >>> orders = pl.DataFrame({
    ...     'store_id': ['S1', 'S1', 'S2'],
    ...     'status': ['completed', 'cancelled', 'completed'],
    ...     'net_sales': [100.0, 50.0, 250.0],
    ... })
    >>> stores = pl.DataFrame({'store_id': ['S1', 'S2'], 'region': ['West', 'East']})
    >>> sales_by_region_pl(orders, stores)['region'].to_list()
    ['East', 'West']
    """
    raise NotImplementedError


def add_rank_within_region(df: pl.DataFrame) -> pl.DataFrame:
    """Add a ``region_rank`` column ranking rows by ``net_sales`` descending within each ``region``.

    Uses dense ranking (1 = highest ``net_sales`` in that region) via a window expression
    (``.over('region')``). Preserves all existing columns.

    >>> df = pl.DataFrame({'region': ['East', 'East', 'West'], 'net_sales': [100.0, 300.0, 50.0]})
    >>> add_rank_within_region(df)['region_rank'].to_list()
    [2, 1, 1]
    """
    raise NotImplementedError


def lazy_monthly(path: str | Path) -> pl.LazyFrame:
    """Return a **LazyFrame** of monthly ``net_sales`` for completed orders from a Parquet file.

    Use ``pl.scan_parquet(path)`` (do NOT call ``.collect()``). Filter to
    ``status == 'completed'``, truncate ``order_date`` to month start (``'1mo'``)
    aliased as ``month``, group by ``month``, sum ``net_sales`` rounded to 2 dp,
    and sort by ``month`` ascending.

    >>> isinstance(lazy_monthly('orders.parquet'), pl.LazyFrame)  # doctest: +SKIP
    True
    """
    raise NotImplementedError


def to_pandas_sorted(df: pl.DataFrame, by: str, descending: bool = False) -> pd.DataFrame:
    """Sort a Polars DataFrame by column ``by`` and convert it to a pandas DataFrame.

    >>> df = pl.DataFrame({'city': ['B', 'A'], 'sales': [20, 10]})
    >>> to_pandas_sorted(df, by='sales')['city'].tolist()
    ['A', 'B']
    """
    raise NotImplementedError
