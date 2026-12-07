"""Grader for 102.04 — Excel automation."""

import openpyxl
import pandas as pd


def _make_sample_wb(path):
    df1 = pd.DataFrame({"region": ["East", "West"], "sales": [100.5, 250.25], "orders": [10, 20]})
    df2 = pd.DataFrame({"sku": ["A1"], "price": [19.99]})
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df1.to_excel(writer, sheet_name="Summary", index=False)
        df2.to_excel(writer, sheet_name="Products", index=False)
    return path


def test_sheet_names(ex, tmp_path):
    p = _make_sample_wb(tmp_path / "multi.xlsx")
    got = ex.sheet_names(p)
    assert got == ["Summary", "Products"], "return all sheet names in workbook order"


def test_write_with_formats(ex, tmp_path):
    df = pd.DataFrame({"region": ["East", "West"], "sales": [1234.5, 678.9]})
    out = tmp_path / "formatted.xlsx"
    got_path = ex.write_with_formats(df, out)
    assert got_path == out and out.exists()
    wb = openpyxl.load_workbook(out)
    try:
        assert "Summary" in wb.sheetnames, "write to a sheet named 'Summary'"
        ws = wb["Summary"]
        assert ws.freeze_panes == "A2", "freeze the header row (freeze_panes at A2)"
        cell_fmt = ws["B2"].number_format or ""
        col_fmt = ws.column_dimensions["B"].number_format or ""
        combined = f"{cell_fmt} {col_fmt}"
        assert "$" in combined and "0.00" in combined, (
            "apply a currency format containing '$' and '0.00' to float columns"
        )
    finally:
        wb.close()


def test_add_total_row(ex, tmp_path):
    p = _make_sample_wb(tmp_path / "totals.xlsx")
    got = ex.add_total_row(p, "Summary")
    assert got == p
    wb = openpyxl.load_workbook(p, data_only=False)
    try:
        ws = wb["Summary"]
        assert ws["A4"].value == "Total"
        assert str(ws["B4"].value).upper() == "=SUM(B2:B3)", "use an Excel =SUM(...) formula"
        assert str(ws["C4"].value).upper() == "=SUM(C2:C3)"
    finally:
        wb.close()


def test_read_range(ex, tmp_path):
    p = _make_sample_wb(tmp_path / "range.xlsx")
    got = ex.read_range(p, "Summary", "A1:B3")
    assert got == [
        ["region", "sales"],
        ["East", 100.5],
        ["West", 250.25],
    ]
