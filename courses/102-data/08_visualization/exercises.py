"""102.08 · Visualization — exercises.

Work in workspace/102.08/exercises.py, then run `uv run course check 102.08`.
Do not call `plt.show()` — return the figure or axes object so tests can inspect it.
"""

from pathlib import Path

import matplotlib.axes
import matplotlib.figure
import matplotlib.ticker
import pandas as pd
import plotly.graph_objects as go


def monthly_line(monthly: pd.Series) -> matplotlib.axes.Axes:
    """Plot a monthly sales Series as a matplotlib line chart and return the Axes.

    Requirements:
    - Plot ``monthly.index`` on the x-axis and ``monthly.values`` on the y-axis.
    - Set a non-empty title and a non-empty y-axis label.
    - Format the y-axis as whole-dollar currency (e.g. ``$12,000``).
    - Do NOT call ``plt.show()``.

    >>> idx = pd.date_range("2024-01-01", periods=3, freq="MS")
    >>> ax = monthly_line(pd.Series([1000.0, 1500.0, 1200.0], index=idx))
    >>> bool(ax.get_title()) and bool(ax.get_ylabel())
    True
    """
    raise NotImplementedError


def category_bar_plotly(df: pd.DataFrame) -> go.Figure:
    """Create a horizontal Plotly Express bar chart of ``net_sales`` by ``category``.

    ``df`` has columns ``category`` and ``net_sales``.
    Sort bars so the largest category appears at the top, set ``orientation='h'``,
    and include a non-empty title.

    >>> sample = pd.DataFrame({"category": ["Apparel", "Outdoor"], "net_sales": [500.0, 900.0]})
    >>> fig = category_bar_plotly(sample)
    >>> fig.data[0].orientation
    'h'
    """
    raise NotImplementedError


def save_png(fig: matplotlib.figure.Figure, path: str | Path) -> Path:
    """Save a matplotlib Figure to ``path`` as PNG and return the ``Path``.

    Create parent directories if needed and use ``bbox_inches='tight'``.

    >>> # save_png(fig, tmp_path / "chart.png").exists() -> True
    """
    raise NotImplementedError


def currency_formatter() -> matplotlib.ticker.FuncFormatter:
    """Return a matplotlib ``FuncFormatter`` that formats numbers as whole dollars.

    For example, ``12500`` -> ``'$12,500'`` and ``0`` -> ``'$0'``.

    >>> fmt = currency_formatter()
    >>> fmt(12500, None)
    '$12,500'
    """
    raise NotImplementedError
