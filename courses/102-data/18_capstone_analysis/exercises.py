"""102.18 · Capstone: end-to-end retail analysis — exercises.

Work in workspace/102.18/exercises.py, then run `uv run course check 102.18`.
Each function is one stage of the Harbor Goods executive analysis pipeline.
"""

from pathlib import Path

import pandas as pd


def load_and_clean(orders_raw: pd.DataFrame) -> pd.DataFrame:
    """Clean a raw Harbor Goods ``orders`` extract.

    Steps:
    1. Drop exact duplicate rows (and duplicate ``order_id`` values, keeping the first).
    2. Parse ``order_date`` with ``format='mixed'`` into ``datetime64``.
    3. Clean ``order_total`` by stripping ``$`` and ``,`` and converting to ``float``.
    4. Keep only rows where ``status == 'completed'``.
    5. Return a new DataFrame with a reset index.

    >>> clean = load_and_clean(orders_raw)
    >>> (clean['status'] == 'completed').all()
    True
    """
    raise NotImplementedError


def actual_vs_target(
    orders: pd.DataFrame,
    stores: pd.DataFrame,
    targets: pd.DataFrame,
) -> pd.DataFrame:
    """Compare monthly actual ``net_sales`` against ``sales_targets`` per region.

    Join ``orders`` to ``stores[['store_id', 'region']]`` on ``store_id``, bucket
    ``order_date`` to month-start (``month``), sum ``net_sales`` as ``actual``,
    and left-join onto ``targets`` on ``['month', 'region']`` (filling missing
    actuals with ``0.0``).

    Columns: ``['month', 'region', 'actual', 'target', 'variance', 'attainment_pct']``
    where:
    - ``target`` is ``target_net_sales``
    - ``variance = round(actual - target, 2)``
    - ``attainment_pct = round(actual / target * 100, 1)`` (``NaN`` where ``target == 0``)
    Sorted by ``['month', 'region']`` with a reset index.

    >>> avt = actual_vs_target(clean_orders, stores, targets)
    >>> list(avt.columns)
    ['month', 'region', 'actual', 'target', 'variance', 'attainment_pct']
    """
    raise NotImplementedError


def region_gap(
    avt: pd.DataFrame,
    region: str,
    start: str,
    end: str,
) -> dict[str, float | int | str]:
    """Summarise the gap between actual and target for one region and inclusive date window.

    Filter ``avt`` to ``region`` and ``start <= month <= end`` (inclusive).
    Return a dict with keys:
    - ``'region'``: str
    - ``'actual'``: float, sum of actual rounded to 2 dp
    - ``'target'``: float, sum of target rounded to 2 dp
    - ``'variance'``: float, ``round(actual - target, 2)``
    - ``'attainment_pct'``: float, ``round(actual / target * 100, 1)`` (``0.0`` if target == 0)
    - ``'months'``: int, number of matching months

    >>> region_gap(avt, 'Northeast', '2025-10-01', '2025-12-01')['months']
    3
    """
    raise NotImplementedError


def quarter_forecast(monthly_sales: pd.Series, periods: int = 3) -> pd.Series:
    """Forecast the next ``periods`` months using a linear trend over the monthly series.

    Fit a degree-1 polynomial (``numpy.polyfit``) on ``t = 0, 1, ..., n - 1``
    against the values of ``monthly_sales``. Predict ``t = n, ..., n + periods - 1``,
    clipped at ``0.0`` and rounded to 2 dp.

    Return a Series indexed by the next ``periods`` month-start timestamps
    (``pd.date_range(last + MS, periods=periods, freq='MS')``), named ``'forecast'``.

    >>> idx = pd.date_range('2025-01-01', periods=6, freq='MS')
    >>> fc = quarter_forecast(pd.Series([100, 110, 120, 130, 140, 150], index=idx), periods=3)
    >>> fc.tolist()
    [160.0, 170.0, 180.0]
    """
    raise NotImplementedError


def write_findings(
    summary: dict[str, float | int | str],
    forecast: pd.Series,
    path: Path,
) -> Path:
    """Write a markdown executive brief to ``path`` and return ``path``.

    The markdown must include:
    - A heading containing the ``region`` name from ``summary``
    - The formatted ``actual``, ``target``, ``variance``, and ``attainment_pct`` values
    - A section listing each forecasted month (``YYYY-MM``) and its forecasted value

    >>> out = write_findings(gap, fc, tmp_path / 'findings.md')
    >>> out.exists()
    True
    """
    raise NotImplementedError
