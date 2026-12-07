import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import tempfile
    from pathlib import Path

    import marimo as mo
    import openpyxl
    import pandas as pd

    from pyclass import data
    from pyclass import lesson as L

    return L, Path, data, mo, openpyxl, pd, tempfile


@app.cell
def _(L):
    L.header("102.04")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Automating Excel without touching the mouse

    Business teams live in Excel. Python gives you two complementary engines:

    | Library | Best for | Strength |
    |---|---|---|
    | **XlsxWriter** | Creating new reports from scratch | Fast, rich formats, charts, tables, conditional formatting |
    | **openpyxl** | Reading & editing existing `.xlsx` files | Preserves existing sheets, adds formulas, reads cell ranges |
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Reading multi-sheet workbooks

    `data.path("orders", size="small", fmt="xlsx")` returns the Harbor Goods multi-sheet workbook.
    Inspect its sheet names with `pd.ExcelFile` before loading only the sheets you need.
    """)
    return


@app.cell
def _(data, pd):
    xlsx_path = data.path("orders", size="small", fmt="xlsx")
    with pd.ExcelFile(xlsx_path) as _xf:
        sheets = list(_xf.sheet_names)
        stores_df = pd.read_excel(_xf, sheet_name="stores")
    print("Workbook:", xlsx_path.name)
    print("Sheets:", sheets)
    stores_df.head()
    return sheets, stores_df, xlsx_path


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Writing polished reports with XlsxWriter

    With `pd.ExcelWriter(..., engine="xlsxwriter")` you can write DataFrames and then add:
    - **Number formats** (`$#,##0.00`)
    - **Frozen header panes** (`freeze_panes(1, 0)`)
    - **Autofilter** and **Excel tables**
    - **Conditional formatting** (3-color scale or data bars)
    - **Native Excel charts**

    All demo files below are written into a temporary directory so the repo stays clean.
    """)
    return


@app.cell
def _(Path, data, pd, tempfile):
    _orders = data.load("orders")
    _stores = data.load("stores")
    region_summary = (
        _orders[_orders["status"] == "completed"]
        .merge(_stores[["store_id", "region"]], on="store_id")
        .groupby("region", as_index=False)
        .agg(orders=("order_id", "count"), net_sales=("net_sales", "sum"))
        .sort_values("net_sales", ascending=False)
        .round(2)
    )

    with tempfile.TemporaryDirectory() as _tmp:
        _out = Path(_tmp) / "harbor_report.xlsx"
        with pd.ExcelWriter(_out, engine="xlsxwriter") as _writer:
            region_summary.to_excel(_writer, sheet_name="Summary", index=False)
            _wb = _writer.book
            _ws = _writer.sheets["Summary"]
            _money = _wb.add_format({"num_format": "$#,##0.00"})
            _ws.freeze_panes(1, 0)
            _ws.autofilter(0, 0, len(region_summary), len(region_summary.columns) - 1)
            _ws.set_column(0, 0, 16)
            _ws.set_column(1, 1, 12)
            _ws.set_column(2, 2, 16, _money)
            _ws.conditional_format(
                1, 2, len(region_summary), 2, {"type": "data_bar", "bar_color": "#4A90D9"}
            )
            _chart = _wb.add_chart({"type": "column"})
            _chart.add_series(
                {
                    "name": "Net Sales",
                    "categories": ["Summary", 1, 0, len(region_summary), 0],
                    "values": ["Summary", 1, 2, len(region_summary), 2],
                }
            )
            _ws.insert_chart("E2", _chart)
        print(f"Wrote formatted report ({_out.stat().st_size:,} bytes) with chart & data bars.")
    region_summary
    return (region_summary,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Editing existing workbooks, formulas vs values & cell ranges (`openpyxl`)

    `XlsxWriter` can only create new files. To **modify** an existing workbook — for example, to
    append a `Total` row with an Excel `=SUM(...)` formula — use `openpyxl`.

    **Formulas vs values:** Python writes the formula text (`=SUM(C2:C6)`), not the evaluated
    number. Excel calculates and caches the value the next time someone opens and saves the file.
    Reading with `data_only=False` returns the formula string; `data_only=True` returns the last
    cached value (which is `None` until Excel evaluates it).
    """)
    return


@app.cell
def _(Path, openpyxl, region_summary, tempfile):
    with tempfile.TemporaryDirectory() as _tmp:
        _out = Path(_tmp) / "editable.xlsx"
        region_summary.to_excel(_out, sheet_name="Summary", index=False)

        _wb = openpyxl.load_workbook(_out)
        _ws = _wb["Summary"]
        _last = _ws.max_row
        _ws.cell(row=_last + 1, column=1, value="Total")
        _ws.cell(row=_last + 1, column=2, value=f"=SUM(B2:B{_last})")
        _ws.cell(row=_last + 1, column=3, value=f"=SUM(C2:C{_last})")
        _wb.save(_out)
        _wb.close()

        _wb2 = openpyxl.load_workbook(_out, data_only=False)
        _ws2 = _wb2["Summary"]
        _rows = [[c.value for c in row] for row in _ws2[f"A1:C{_last + 1}"]]
        _wb2.close()
    for _r in _rows:
        print(_r)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Appendix · Macro-enabled workbooks (`.xlsm` and VBA)

    Python libraries like `openpyxl` can preserve an existing VBA binary (`vbaProject.bin`) when
    opening a `.xlsm` file with `keep_vba=True`, **but Python cannot execute Excel VBA macros**.
    If you truly need to drive a live Excel desktop instance and run macros on Windows or macOS,
    look at **`xlwings`**.
    """)
    return


@app.cell
def _(mo, sheets):
    sheet_picker = mo.ui.dropdown(options=sheets, value=sheets[0], label="Preview sheet:")
    sheet_picker
    return (sheet_picker,)


@app.cell
def _(pd, sheet_picker, xlsx_path):
    pd.read_excel(xlsx_path, sheet_name=sheet_picker.value).head(5)
    return


@app.cell
def _(L):
    q = L.quiz(
        "You wrote `=SUM(B2:B10)` with openpyxl and immediately reopened the file with `data_only=True`. What do you get?",
        [
            "The calculated sum",
            "None — because openpyxl does not evaluate Excel formulas",
            "A FormulaError exception",
        ],
        answer="None — because openpyxl does not evaluate Excel formulas",
        why="openpyxl writes formula strings; Excel only caches the evaluated result when the workbook is opened and saved in Excel.",
    )
    q.ui
    return (q,)


@app.cell
def _(q):
    q.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Trying to edit an existing workbook with XlsxWriter",
                "XlsxWriter always overwrites the file. Use `openpyxl.load_workbook(...)` to edit existing workbooks.",
            ),
            (
                "Leaving Excel files open on Windows",
                "Always use `with pd.ExcelFile(...)` or `wb.close()` so Windows does not lock the file.",
            ),
            (
                "Expecting openpyxl to run VBA macros",
                "Python cannot execute VBA. Move the logic to Python, or use `xlwings` if Excel desktop automation is required.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.04")
    return


if __name__ == "__main__":
    app.run()
