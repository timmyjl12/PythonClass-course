import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import logging
    import traceback
    from datetime import date

    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, data, date, logging, mo, traceback


@app.cell
def _(L):
    L.header("101.15")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Debugging is a process, not guesswork

    Every programmer writes bugs. The difference between getting stuck for an hour and
    fixing a bug in two minutes is having a repeatable **debugging loop**:

    1. **Reproduce** — trigger the bug reliably with the smallest input you can.
    2. **Isolate** — narrow down *which* function or line goes wrong.
    3. **Hypothesise** — form a specific guess about *why*.
    4. **Test** — check your guess with a print, a log, an assertion, or a debugger.

    Change one thing at a time. Random edits hide the real cause.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Print debugging with f-string `=`

    Adding `=` inside an f-string prints both the **expression** and its **value**.
    It is the fastest way to inspect variables without typing their names twice.
    """)
    return


@app.cell
def _(data):
    _orders = data.load("orders")
    _sample = _orders.iloc[0]
    _subtotal = float(_sample["subtotal"])
    _discount = float(_sample["discount_amount"])
    _net = float(_sample["net_sales"])
    print(f"{_subtotal=}, {_discount=}, {_net=}")
    print(f"{_subtotal - _discount = :.2f}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## A light preview of `logging`

    `print()` is great for quick checks, but you have to delete every `print()` before
    shipping code. The standard-library **`logging`** module lets you leave diagnostic
    messages in your code and control how loud they are with a level
    (`DEBUG`, `INFO`, `WARNING`, `ERROR`).
    """)
    return


@app.cell
def _(logging):
    _logger = logging.getLogger("harbor.demo")
    _logger.setLevel(logging.DEBUG)
    if not _logger.handlers:
        _handler = logging.StreamHandler()
        _handler.setFormatter(logging.Formatter("%(levelname)s | %(message)s"))
        _logger.addHandler(_handler)

    _logger.debug("Checking order total calculation")
    _logger.info("Loaded 400 orders")
    _logger.warning("Guest order has no customer_id")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `breakpoint()` and `pdb`

    When prints are not enough, Python's built-in **`breakpoint()`** pauses your script
    and opens **`pdb`** (the Python debugger) right at that line. We do not run it
    inside a notebook because it waits for keyboard input, but these five commands
    cover 95% of sessions:

    | Command | Meaning |
    |---|---|
    | `n` (next) | Run the current line and stop at the next one |
    | `s` (step) | Step *into* a function call |
    | `c` (continue) | Keep running until the next breakpoint or end |
    | `p expr` | Print the value of `expr` right now |
    | `q` (quit) | Abort the debugging session |
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The VS Code debugger

    If you prefer a visual debugger, VS Code wraps the same engine:

    - Click in the gutter left of a line number to drop a **red dot** (breakpoint).
    - Press **F5** (or click *Debug Python File*) to run until that line.
    - Inspect **Variables** and the **Call Stack** in the left sidebar.
    - Use the top bar to **Step Over** (F10), **Step Into** (F11), or **Continue** (F5).
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `assert` as a guard

    An **`assert`** statement checks a condition that *must* be true. If it is false,
    Python raises `AssertionError` immediately with your message—catching bugs close
    to where they happen instead of ten functions later.
    """)
    return


@app.cell
def _():
    def apply_discount(price: float, discount_pct: float) -> float:
        assert price >= 0, f"price must be non-negative, got {price}"
        assert 0.0 <= discount_pct <= 1.0, f"discount_pct must be 0..1, got {discount_pct}"
        return round(price * (1.0 - discount_pct), 2)

    print("valid:", apply_discount(40.0, 0.15))
    try:
        apply_discount(40.0, 15.0)  # passed 15 instead of 0.15
    except AssertionError as exc:
        print("caught bug early:", exc)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Reading tracebacks with the `traceback` module

    Always read a Python **traceback** from the **bottom up**:
    - The **last line** names the exception type and message.
    - The frame right above it is the exact line that failed.
    - The `traceback` module lets you format an exception as text for logs.
    """)
    return


@app.cell
def _(L):
    def parse_qty(raw: str) -> int:
        return int(raw)

    def line_total(raw_qty: str, price: float) -> float:
        return parse_qty(raw_qty) * price

    try:
        line_total("three", 9.99)
    except ValueError:
        print(
            L.traceback_text()
        )  # traceback.format_exc(), with marimo's temp file shown as lesson.py
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Rubber-ducking

    **Rubber-duck debugging** means explaining your code line by line out loud—to a
    colleague, a notebook, or a rubber duck on your desk. Explaining what each line
    *should* do forces you to notice where the code actually does something else.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Practice: three buggy functions

    Let's trace and fix three classic bugs: an off-by-one error, mutating while
    iterating, and dividing by the wrong value.
    """)
    return


@app.cell
def _(mo):
    bug_choice = mo.ui.dropdown(
        options={
            "1. Off-by-one in average()": "off_by_one",
            "2. Wrong attribute in days_between()": "wrong_attr",
            "3. Wrong denominator in percent_change()": "wrong_denom",
        },
        value="1. Off-by-one in average()",
        label="Inspect a bug",
    )
    bug_choice
    return (bug_choice,)


@app.cell
def _(bug_choice, date, mo):
    if bug_choice.value == "off_by_one":
        _msg = (
            "**Bug:** `sum(xs) / (len(xs) - 1)` divides by `n - 1` instead of `n`.\n\n"
            "For `[10, 20, 30]`, buggy returns `30.0`, fixed returns `20.0`."
        )
    elif bug_choice.value == "wrong_attr":
        _d1, _d2 = date(2025, 1, 1), date(2025, 1, 10)
        _msg = (
            "**Bug:** `abs(d2.day - d1.day)` ignores months and years.\n\n"
            f"Use `abs((d2 - d1).days)`: `{abs((_d2 - _d1).days)}` days."
        )
    else:
        _msg = (
            "**Bug:** `(new - old) / new * 100` divides by `new` instead of `old`.\n\n"
            "From 100 to 125 is a **25.0%** increase, not 20.0%."
        )
    mo.md(_msg)
    return


@app.cell
def _(L):
    q = L.quiz(
        "A function returns the wrong number for one specific order, but does not crash. What is the best first step?",
        [
            "Rewrite the function from scratch",
            "Reproduce the failure on that single order and inspect intermediate values",
            "Wrap the whole function in try/except",
            "Add random print statements to unrelated files",
        ],
        answer="Reproduce the failure on that single order and inspect intermediate values",
        why="Reproducing with the smallest failing input and inspecting intermediate values isolates the exact line that diverges.",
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
                "Changing three lines at once while debugging",
                "Change one thing, re-run, and check the result so you know what actually fixed it.",
            ),
            (
                "Reading only the top of a traceback",
                "Start at the bottom: the last line is the error type and message; the frame above it is where it blew up.",
            ),
            (
                "Using `assert` to validate untrusted user input",
                "Use `if ...: raise ValueError(...)` for user input; `assert` is for internal programmer invariants.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.15")
    return


if __name__ == "__main__":
    app.run()
