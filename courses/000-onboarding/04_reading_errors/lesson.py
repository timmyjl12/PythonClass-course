import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import traceback
    from pathlib import Path

    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, Path, data, mo, traceback


@app.cell
def _(L):
    L.header("000.04")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Errors are clues, not grades

    Every Python programmer sees errors every day. An error message is Python telling you
    exactly where it got stuck and why. Learning to read one calmly is one of the fastest
    ways to get better at coding.

    When something goes wrong, Python prints a **traceback** — the chain of function calls
    that led to the problem.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## How to read a traceback: bottom up

    A traceback can look intimidating because it is long. The trick is to read it
    **from the bottom up**:

    1. **The very last line** tells you the **error type** and **message** (for example,
       `ZeroDivisionError: division by zero`).
    2. **The lines just above it** show the exact file, line number, and code that failed.
    3. **Ignore library internals at first.** Scan upward until you see *your own file*.
       That is almost always where the fix belongs.
    """)
    return


@app.cell
def _(L):
    def _divide(a, b):
        return a / b

    def _average_order(total, count):
        return _divide(total, count)

    try:
        _average_order(120.0, 0)
    except ZeroDivisionError:
        print(
            L.traceback_text()
        )  # traceback.format_exc(), with marimo's temp file shown as lesson.py
    return


@app.cell
def _(mo):
    mo.md(r"""
    Notice how the bottom line gives you the headline (`ZeroDivisionError: division by zero`),
    and the frames above it show `_average_order` calling `_divide`. In a real project, you
    would check why `count` was `0` before dividing.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The 9 exceptions you will meet most often

    Let's trigger each common exception safely inside `try / except` using Harbor Goods data,
    so you can recognise them on sight.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders")
    sample_order = orders.iloc[0].to_dict()
    sample_channels = orders["channel"].head(3).tolist()
    print("Sample order keys:", list(sample_order.keys())[:5])
    print("Sample channels:", sample_channels)
    return orders, sample_channels, sample_order


@app.cell
def _(mo):
    mo.md(r"""
    ### 1. NameError, TypeError, and ValueError

    - **`NameError`**: Python does not recognise a variable or function name (often a typo or a cell you have not run yet).
    - **`TypeError`**: You used the wrong type for an operation (like adding text to a number).
    - **`ValueError`**: The type is right, but the value itself does not make sense (like turning `"abc"` into an integer).
    """)
    return


@app.cell
def _(sample_order):
    for _label, _fn in [
        ("NameError", lambda: eval("order_totl")),
        ("TypeError", lambda: sample_order["order_id"] + 10),
        ("ValueError", lambda: int("not-a-number")),
    ]:
        try:
            _fn()
        except Exception as _exc:
            print(f"{_label} -> {type(_exc).__name__}: {_exc}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### 2. KeyError, IndexError, and AttributeError

    - **`KeyError`**: A dictionary key (or DataFrame column) does not exist.
    - **`IndexError`**: A list position is out of range (remember: Python counts from `0`).
    - **`AttributeError`**: An object does not have that method or property.
    """)
    return


@app.cell
def _(sample_channels, sample_order):
    for _label, _fn in [
        ("KeyError", lambda: sample_order["nonexistent_column"]),
        ("IndexError", lambda: sample_channels[99]),
        ("AttributeError", lambda: sample_order["order_total"].upper()),
    ]:
        try:
            _fn()
        except Exception as _exc:
            print(f"{_label} -> {type(_exc).__name__}: {_exc}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### 3. ZeroDivisionError, FileNotFoundError, and ModuleNotFoundError

    - **`ZeroDivisionError`**: You divided by `0`.
    - **`FileNotFoundError`**: The file path does not exist (check spelling and working directory).
    - **`ModuleNotFoundError`**: Python cannot find an imported package (did you run with `uv run`?).
    """)
    return


@app.cell
def _(Path):
    import importlib

    for _label, _fn in [
        ("ZeroDivisionError", lambda: 100 / 0),
        ("FileNotFoundError", lambda: Path("no_such_harbor_file.csv").read_text()),
        ("ModuleNotFoundError", lambda: importlib.import_module("no_such_pkg_xyz")),
    ]:
        try:
            _fn()
        except Exception as _exc:
            print(f"{_label} -> {type(_exc).__name__}: {_exc}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Interactive: inspect an error

    Pick an exception below to see a real traceback and a plain-English explanation.
    """)
    return


@app.cell
def _(mo):
    error_picker = mo.ui.dropdown(
        options=[
            "NameError",
            "TypeError",
            "KeyError",
            "IndexError",
            "AttributeError",
            "ValueError",
            "ZeroDivisionError",
            "FileNotFoundError",
            "ModuleNotFoundError",
        ],
        value="KeyError",
        label="Choose an exception",
    )
    error_picker
    return (error_picker,)


@app.cell
def _(L, Path, error_picker, mo, sample_channels, sample_order, traceback):
    import importlib as _importlib

    _demos = {
        "NameError": (
            lambda: eval("missing_var"),
            "Check the spelling of the variable or function name, and make sure it was defined before use.",
        ),
        "TypeError": (
            lambda: "Order " + 42,
            "Check the types of the values you are combining. Use `type(x)` to inspect them.",
        ),
        "KeyError": (
            lambda: sample_order["discount_code"],
            "The key is not in the dictionary or table. Print `.keys()` or `.columns` to see what is there.",
        ),
        "IndexError": (
            lambda: sample_channels[10],
            "The list is shorter than the index you asked for. Check `len(...)` first.",
        ),
        "AttributeError": (
            lambda: (12.50).strip(),
            "That type does not have that method. Check `type(x)` — you may have a number or `None` instead of a string.",
        ),
        "ValueError": (
            lambda: int("12.50"),
            "The type is right (a string), but the contents cannot be converted directly.",
        ),
        "ZeroDivisionError": (
            lambda: 50 / 0,
            "Guard against a zero denominator with an `if count == 0:` check before dividing.",
        ),
        "FileNotFoundError": (
            lambda: Path("missing_orders.csv").read_text(),
            "Double-check the file path and your current working directory.",
        ),
        "ModuleNotFoundError": (
            lambda: _importlib.import_module("nonexistent_library_abc"),
            "Make sure the package is installed and you are running inside `uv run`.",
        ),
    }
    _fn, _tip = _demos[error_picker.value]
    try:
        _fn()
        _tb = ""
    except Exception:
        _tb = L.traceback_text()
    mo.md(f"**What it means:** {_tip}\n\n```text\n{_tb.strip()}\n```")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## How to search for an error

    When an error is unfamiliar, copy the **last line** (the exception name and message) into
    a search engine — **minus** your own file paths and variable names.

    - **Good search:** `python TypeError can only concatenate str not int to str`
    - **Too specific:** `TypeError in D:\Users\alex\my_harbor_script.py line 42`
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Writing a minimal reproducible example (MRE)

    If you ask a colleague for help, give them a **minimal reproducible example**:

    1. **What you tried:** the smallest 5–10 lines of code that still trigger the error.
    2. **What you expected:** e.g. "I expected the average order total to be 45.20."
    3. **What actually happened:** the full traceback (not just "it didn't work").
    4. **Your environment:** Python version and OS if relevant (`uv run course doctor`).

    Half the time, shrinking your code down to 5 lines reveals the bug before you even hit send.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Asking an AI assistant well

    AI assistants are great rubber ducks and debuggers, if you use them carefully:

    - **Give context:** paste the short code snippet, the exact error message, and what you
      want the code to do.
    - **Ask "why", not just "fix it":** understanding the cause stops the same bug from
      coming back tomorrow.
    - **Always test the answer:** run it yourself and check edge cases. AI can sound confident
      while being subtly wrong.
    - **Never paste secrets or private data** into a public chat.
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "You see a 30-line traceback. Where should you look first?",
        [
            "The very top line",
            "The very bottom line (error type and message), then upward to your own file",
            "Delete the code and start over",
        ],
        answer="The very bottom line (error type and message), then upward to your own file",
        why="Python puts the error type and message at the bottom, and the most recent calls right above it.",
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
                "Only reading the first line of a traceback",
                "read from the bottom up — the answer is at the end",
            ),
            (
                "Screenshot of half an error message",
                "copy and paste the full text of the traceback",
            ),
            (
                "Ignoring `None` in an `AttributeError`",
                "`'NoneType' object has no attribute ...` means a variable is `None` when you expected something else",
            ),
            ("Pasting an AI fix without running it", "always run the code and check it with tests"),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("000.04")
    return


if __name__ == "__main__":
    app.run()
