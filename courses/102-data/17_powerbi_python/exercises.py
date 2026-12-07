"""102.17 · Power BI with Python — exercises.

Work in workspace/102.17/exercises.py, then run `uv run course check 102.17`.
"""

from pathlib import Path

import pandas as pd


def build_date_table(
    start: str,
    end: str,
    fiscal_start_month: int = 1,
) -> pd.DataFrame:
    """Build a Power BI-ready calendar dimension with one row per day.

    Columns (in order):
    - ``date``: datetime64[ns] (every day from ``start`` to ``end`` inclusive)
    - ``year``: int
    - ``month``: int (1-12)
    - ``month_name``: str (e.g. 'January')
    - ``quarter``: int (1-4)
    - ``iso_week``: int (1-53)
    - ``is_weekend``: bool (True for Saturday/Sunday)
    - ``fiscal_year``: int (if ``fiscal_start_month == 1``, equals ``year``;
      otherwise months >= ``fiscal_start_month`` belong to ``year + 1``)

    >>> cal = build_date_table('2025-01-01', '2025-01-03')
    >>> list(cal.columns)
    ['date', 'year', 'month', 'month_name', 'quarter', 'iso_week', 'is_weekend', 'fiscal_year']
    >>> len(cal)
    3
    """
    raise NotImplementedError


def fact_sales(orders: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    """Build a line-level sales fact table for completed orders only.

    Join ``items`` to completed ``orders`` on ``order_id`` and return columns:
    ``['order_id', 'line_no', 'order_date', 'store_id', 'customer_id', 'product_id', 'channel', 'quantity', 'net_amount']``.
    Reset the index.

    >>> import pandas as pd
    >>> o = pd.DataFrame({
    ...     'order_id': ['O1', 'O2'],
    ...     'order_date': pd.to_datetime(['2025-01-01', '2025-01-02']),
    ...     'store_id': ['S001', 'S001'],
    ...     'customer_id': ['C1', 'C2'],
    ...     'channel': ['store', 'web'],
    ...     'status': ['completed', 'cancelled'],
    ... })
    >>> it = pd.DataFrame({
    ...     'order_id': ['O1', 'O2'],
    ...     'line_no': [1, 1],
    ...     'product_id': ['P1', 'P2'],
    ...     'quantity': [2, 1],
    ...     'net_amount': [40.0, 20.0],
    ... })
    >>> len(fact_sales(o, it))
    1
    """
    raise NotImplementedError


def dim_product(products: pd.DataFrame) -> pd.DataFrame:
    """Build a product dimension with an integer surrogate key ``product_key``.

    Sort by ``product_id`` ascending, drop duplicate ``product_id`` rows (keep first),
    and add ``product_key`` starting at 1 (1, 2, 3, ...).
    Return columns: ``['product_key', 'product_id', 'sku', 'product_name', 'category', 'subcategory', 'brand', 'list_price']``.

    >>> import pandas as pd
    >>> p = pd.DataFrame({
    ...     'product_id': ['P2', 'P1'], 'sku': ['S2', 'S1'],
    ...     'product_name': ['B', 'A'], 'category': ['C', 'C'],
    ...     'subcategory': ['Sub', 'Sub'], 'brand': ['Br', 'Br'],
    ...     'list_price': [20.0, 10.0],
    ... })
    >>> dim_product(p)[['product_key', 'product_id']].to_dict('records')
    [{'product_key': 1, 'product_id': 'P1'}, {'product_key': 2, 'product_id': 'P2'}]
    """
    raise NotImplementedError


def export_star(tables: dict[str, pd.DataFrame], folder: Path) -> list[Path]:
    """Export each ``name -> DataFrame`` in ``tables`` to ``folder / f'{name}.parquet'``.

    Creates ``folder`` if it does not exist. Returns the sorted list of written ``Path`` objects.

    >>> import tempfile, pandas as pd
    >>> with tempfile.TemporaryDirectory() as d:
    ...     paths = export_star({'dim_store': pd.DataFrame({'store_id': ['S000']})}, Path(d))
    ...     [p.name for p in paths]
    ['dim_store.parquet']
    """
    raise NotImplementedError
