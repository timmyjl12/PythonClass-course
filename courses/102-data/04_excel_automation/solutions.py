"""102.04 · Excel automation — reference solutions."""

from __future__ import annotations

from pathlib import Path

import openpyxl
import pandas as pd
from openpyxl.utils import get_column_letter


def sheet_names(path: str | Path) -> list[str]:
    """Return the list of worksheet names in an Excel workbook."""
    with pd.ExcelFile(path) as xf:
        return list(xf.sheet_names)


def write_with_formats(df: pd.DataFrame, path: str | Path) -> Path:
    """Write df to 'Summary' with frozen header row and currency format on float columns."""
    out_path = Path(path)
    with pd.ExcelWriter(out_path, engine="xlsxwriter") as writer:
        df.to_excel(writer, sheet_name="Summary", index=False)
        wb = writer.book
        ws = writer.sheets["Summary"]
        money_fmt = wb.add_format({"num_format": "$#,##0.00"})
        ws.freeze_panes(1, 0)
        for idx, col in enumerate(df.columns):
            if pd.api.types.is_float_dtype(df[col]):
                ws.set_column(idx, idx, 14, money_fmt)
            else:
                ws.set_column(idx, idx, 16)
    return out_path


def add_total_row(path: str | Path, sheet: str) -> Path:
    """Append a Total row with =SUM(...) formulas for numeric columns."""
    out_path = Path(path)
    wb = openpyxl.load_workbook(out_path)
    try:
        ws = wb[sheet]
        last_data_row = ws.max_row
        total_row = last_data_row + 1
        ws.cell(row=total_row, column=1, value="Total")
        for col_idx in range(2, ws.max_column + 1):
            sample_val = ws.cell(row=2, column=col_idx).value
            if isinstance(sample_val, (int, float)) and not isinstance(sample_val, bool):
                col_letter = get_column_letter(col_idx)
                ws.cell(
                    row=total_row,
                    column=col_idx,
                    value=f"=SUM({col_letter}2:{col_letter}{last_data_row})",
                )
        wb.save(out_path)
    finally:
        wb.close()
    return out_path


def read_range(path: str | Path, sheet: str, cell_range: str) -> list[list]:
    """Read a rectangular Excel range as a list of row lists."""
    wb = openpyxl.load_workbook(path, data_only=False)
    try:
        ws = wb[sheet]
        cells = ws[cell_range]
        if not isinstance(cells, tuple):
            return [[cells.value]]
        return [[cell.value for cell in row] for row in cells]
    finally:
        wb.close()
