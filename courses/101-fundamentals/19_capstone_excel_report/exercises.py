"""101.19 · Capstone: monthly sales report to Excel — exercises.

Work in workspace/101.19/exercises.py (created by `uv run course start 101.19`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.19`.
"""

from pathlib import Path

import pandas as pd


def kpis(orders: pd.DataFrame) -> dict[str, int | float]:
    """Compute top-line KPIs from an ``orders`` DataFrame.

    Returns a dict with four keys:
    - ``"orders"``: count of completed orders (``int``)
    - ``"net_sales"``: sum of ``net_sales`` for completed orders, rounded to 2 decimals (``float``)
    - ``"aov"``: average order value (``net_sales / orders``) for completed orders, rounded to 2 decimals (``0.0`` if none)
    - ``"cancel_rate"``: percentage of all orders with ``status == 'cancelled'``, rounded to 1 decimal (``0.0`` if empty)

    >>> import pandas as pd
    >>> df = pd.DataFrame({"status": ["completed", "cancelled"], "net_sales": [100.0, 50.0]})
    >>> kpis(df)
    {'orders': 1, 'net_sales': 100.0, 'aov': 100.0, 'cancel_rate': 50.0}
    """
    raise NotImplementedError


def sales_by_month(orders: pd.DataFrame) -> pd.DataFrame:
    """Return monthly sales for completed orders, including year-to-date (YTD) sales.

    Columns: ``["month", "orders", "net_sales", "ytd_net_sales"]``.
    - ``month``: ``YYYY-MM`` string, sorted ascending.
    - ``orders``: number of completed orders in that month.
    - ``net_sales``: sum of ``net_sales`` in that month, rounded to 2 decimals.
    - ``ytd_net_sales``: cumulative ``net_sales`` within each calendar year, rounded to 2 decimals.

    >>> import pandas as pd
    >>> df = pd.DataFrame({
    ...     "order_id": ["O1", "O2"],
    ...     "order_date": ["2024-01-10", "2024-02-05"],
    ...     "status": ["completed", "completed"],
    ...     "net_sales": [100.0, 150.0],
    ... })
    >>> list(sales_by_month(df)["ytd_net_sales"])
    [100.0, 250.0]
    """
    raise NotImplementedError


def region_category_pivot(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    products: pd.DataFrame,
    stores: pd.DataFrame,
) -> pd.DataFrame:
    """Return a Region x Category pivot table of ``net_amount`` for completed orders.

    - Index: ``region`` (sorted A->Z)
    - Columns: ``category`` (sorted A->Z)
    - Values: sum of ``net_amount``, missing combinations filled with ``0.0``, rounded to 2 decimals.

    >>> # pivot.loc["Northeast", "Kitchen"] -> float
    """
    raise NotImplementedError


def top_products(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    products: pd.DataFrame,
    n: int = 10,
) -> pd.DataFrame:
    """Return the top ``n`` products by ``net_sales`` across completed orders.

    Columns: ``["product_id", "product_name", "category", "units", "net_sales"]``.
    Sorted by ``net_sales`` descending, ``reset_index(drop=True)``, ``net_sales`` rounded to 2 decimals.

    >>> # len(top_products(orders, order_items, products, n=5)) <= 5
    """
    raise NotImplementedError


def build_report(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    products: pd.DataFrame,
    stores: pd.DataFrame,
    out_path: Path | str,
) -> Path:
    """Write a formatted multi-sheet Excel report and return ``Path(out_path)``.

    Sheets (exact names):
    1. ``"Summary"`` — KPI table (Metric, Value)
    2. ``"Sales by Month"`` — monthly table + native Excel line chart of ``net_sales``
    3. ``"Region x Category"`` — region x category pivot table
    4. ``"Top 10 Products"`` — top 10 products table

    Use xlsxwriter formatting (bold headers, currency format, column widths, freeze panes).

    >>> # path = build_report(orders, order_items, products, stores, tmp_path / "report.xlsx")
    >>> # path.exists() -> True
    """
    raise NotImplementedError
