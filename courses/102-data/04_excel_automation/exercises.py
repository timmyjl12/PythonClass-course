"""102.04 · Excel automation — exercises.

Work in workspace/102.04/exercises.py, then run `uv run course check 102.04`.
"""

from pathlib import Path

import pandas as pd


def sheet_names(path: str | Path) -> list[str]:
    """Return the list of worksheet names in the Excel workbook at ``path``.

    >>> # sheet_names('harbor_goods.xlsx') -> ['stores', 'products', ...]
    """
    raise NotImplementedError


def write_with_formats(df: pd.DataFrame, path: str | Path) -> Path:
    """Write ``df`` to an Excel workbook at ``path`` on a sheet named ``'Summary'``.

    Requirements:
    - Freeze the top header row (``freeze_panes`` at ``A2``).
    - Apply a currency number format (containing ``'$'`` and ``'0.00'``, e.g. ``'$#,##0.00'``)
      to every floating-point column.
    - Return ``Path(path)``.

    >>> # write_with_formats(df, tmp_path / 'report.xlsx')
    """
    raise NotImplementedError


def add_total_row(path: str | Path, sheet: str) -> Path:
    """Append a ``'Total'`` row to ``sheet`` in the existing workbook at ``path``.

    - Put ``'Total'`` in column A of the new row.
    - For every column B..last whose row 2 value is numeric (int or float, not bool),
      write an Excel ``=SUM(...)`` formula covering rows ``2`` through the last data row.
    - Save the workbook in place and return ``Path(path)``.

    >>> # add_total_row(tmp_path / 'report.xlsx', 'Summary')
    """
    raise NotImplementedError


def read_range(path: str | Path, sheet: str, cell_range: str) -> list[list]:
    """Read a rectangular range such as ``'A1:C5'`` from ``sheet`` as a list of row lists.

    >>> # read_range(tmp_path / 'report.xlsx', 'Summary', 'A1:B2')
    """
    raise NotImplementedError
