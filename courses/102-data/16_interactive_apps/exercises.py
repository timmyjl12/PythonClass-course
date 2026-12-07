"""102.16 · Interactive apps — exercises.

Work in workspace/102.16/exercises.py, then run `uv run course check 102.16`.
Each function is a pure helper that powers an interactive dashboard.
"""

from collections.abc import Iterable

import pandas as pd


def filter_orders(
    orders: pd.DataFrame,
    channels: Iterable[str],
    start: str | pd.Timestamp,
    end: str | pd.Timestamp,
) -> pd.DataFrame:
    """Return completed orders matching ``channels`` and ``start <= order_date <= end``.

    Parameters
    ----------
    orders : pd.DataFrame
        Harbor orders table (must contain ``status``, ``channel``, ``order_date``).
    channels : Iterable[str]
        Allowed channel names, e.g. ``["web", "store"]``.
    start, end : str or pd.Timestamp
        Inclusive date bounds.

    Returns
    -------
    pd.DataFrame
        A filtered copy of ``orders``.

    Examples
    --------
    >>> import pandas as pd
    >>> df = pd.DataFrame({
    ...     "order_id": ["O1", "O2", "O3"],
    ...     "order_date": pd.to_datetime(["2025-01-10", "2025-02-10", "2025-02-15"]),
    ...     "channel": ["web", "web", "store"],
    ...     "status": ["completed", "cancelled", "completed"],
    ...     "net_sales": [50.0, 40.0, 30.0],
    ... })
    >>> filter_orders(df, ["web"], "2025-01-01", "2025-02-28")["order_id"].tolist()
    ['O1']
    """
    raise NotImplementedError


def kpi_cards(df: pd.DataFrame) -> dict[str, int | float]:
    """Compute summary KPIs from a filtered orders DataFrame.

    Returns a dict with keys:
    - ``orders``: integer row count
    - ``net_sales``: total ``net_sales`` rounded to 2 decimal places (``0.0`` when empty)
    - ``avg_order``: mean ``net_sales`` rounded to 2 decimal places (``0.0`` when empty)

    Examples
    --------
    >>> import pandas as pd
    >>> kpi_cards(pd.DataFrame({"net_sales": [10.0, 20.0]}))
    {'orders': 2, 'net_sales': 30.0, 'avg_order': 15.0}
    """
    raise NotImplementedError


def top_n_table(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Return the top ``n`` stores by total ``net_sales``.

    Groups ``df`` by ``store_id``, aggregates ``orders`` (count of ``order_id``)
    and ``net_sales`` (sum of ``net_sales``, rounded to 2 decimal places),
    sorts descending by ``net_sales``, and returns at most ``n`` rows with
    columns ``["store_id", "orders", "net_sales"]``.

    Examples
    --------
    >>> import pandas as pd
    >>> df = pd.DataFrame({
    ...     "order_id": ["O1", "O2", "O3"],
    ...     "store_id": ["S001", "S002", "S001"],
    ...     "net_sales": [40.0, 100.0, 80.0],
    ... })
    >>> top_n_table(df, n=1)["store_id"].tolist()
    ['S001']
    """
    raise NotImplementedError
