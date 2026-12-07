import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, data, mo


@app.cell
def _(L):
    L.header("101.09")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `try` / `except` / `else` / `finally`

    Real data is messy: missing fields, `"$1,234.50"` stored as text, or a zero denominator.
    Instead of letting your whole script crash, wrap the risky step in `try` / `except`.

    - `try`: code that might raise an exception
    - `except SomeError`: runs only if that specific error happens
    - `else`: runs only if **no** exception happened
    - `finally`: **always** runs (great for cleanup)
    """)
    return


@app.cell
def _():
    def divide_demo(a: float, b: float) -> None:
        try:
            result = a / b
        except ZeroDivisionError:
            print(f"{a} / {b} -> cannot divide by zero")
        else:
            print(f"{a} / {b} = {result:.2f}")
        finally:
            print("  (done)")

    divide_demo(100, 4)
    divide_demo(100, 0)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Raising errors, custom exceptions, and `raise ... from`

    When your own function gets invalid input, **raise** an exception with a clear message.
    Subclassing `ValueError` creates a **custom exception** that callers can catch specifically
    *or* as a standard `ValueError`. Use `raise ... from err` to preserve the original cause.
    """)
    return


@app.cell
def _():
    class InvalidQuantityError(ValueError):
        """Raised when an order quantity is not a positive integer."""

    def parse_quantity(raw: str) -> int:
        try:
            qty = int(raw)
        except ValueError as err:
            raise InvalidQuantityError(f"Not an integer: {raw!r}") from err
        if qty <= 0:
            raise InvalidQuantityError(f"Quantity must be > 0, got {qty}")
        return qty

    for _sample in ["3", "-2", "two"]:
        try:
            print(_sample, "->", parse_quantity(_sample))
        except InvalidQuantityError as err:
            print(_sample, "-> ERROR:", err)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Interactive: try parsing a money string

    Type any string below (like `$1,234.50` or `free`) to see `try` / `except` validate it.
    """)
    return


@app.cell
def _(mo):
    money_input = mo.ui.text(value="$1,234.50", label="Amount text")
    money_input
    return (money_input,)


@app.cell
def _(mo, money_input):
    _raw = money_input.value.strip()
    try:
        _cleaned = _raw.removeprefix("$").replace(",", "")
        if not _cleaned:
            raise ValueError("empty string")
        _val = float(_cleaned)
        _msg = f"Parsed successfully: **`{_val:.2f}`**"
    except ValueError as err:
        _msg = f"`ValueError`: could not parse `{_raw!r}` ({err})"
    mo.md(_msg)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## EAFP vs LBYL

    Python prefers **EAFP** (*Easier to Ask for Forgiveness than Permission*): try the
    operation and catch the expected exception, rather than **LBYL** (*Look Before You Leap*:
    checking every precondition upfront).
    """)
    return


@app.cell
def _():
    prices = {"mug": 14.50}
    _p1 = prices["kettle"] if "kettle" in prices else 0.0  # noqa: SIM401
    try:
        _p2 = prices["kettle"]
    except KeyError:
        _p2 = 0.0
    print("LBYL:", _p1, "| EAFP:", _p2)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Context managers (`with`) — automatic cleanup

    A `with` block guarantees cleanup even if an error happens inside it—just like `finally`,
    but shorter and harder to forget. You will use `with` for files, temp folders, and
    database connections.
    """)
    return


@app.cell
def _():
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "note.txt"
        p.write_text("Harbor Goods", encoding="utf-8")
        print("inside with, exists?", p.exists(), "content:", p.read_text(encoding="utf-8"))
    print("after with, exists?", p.exists())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Validating messy Harbor data

    Harbor's `raw` variant has `order_total` values formatted as strings like `"$1,234.50"`.
    Let's parse them safely and count how many rows needed cleaning.
    """)
    return


@app.cell
def _(data):
    raw_orders = data.load("orders", variant="raw")
    _parsed_ok = 0
    _needed_cleaning = 0
    for _val in raw_orders["order_total"].tolist():
        try:
            float(_val)
            _parsed_ok += 1
        except (ValueError, TypeError):
            _cleaned = str(_val).strip().removeprefix("$").replace(",", "")
            float(_cleaned)
            _needed_cleaning += 1
    print(f"Direct floats: {_parsed_ok}, needed string cleaning: {_needed_cleaning}")
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "Why should you avoid a bare `except:` (or `except Exception:` everywhere)?",
        [
            "It is slower than `if`",
            "It hides unexpected bugs and makes debugging much harder",
            "Python forbids it with a SyntaxError",
        ],
        answer="It hides unexpected bugs and makes debugging much harder",
        why="Catch only the specific exception(s) you expect to handle so real bugs still surface.",
    )
    q1.ui
    return (q1,)


@app.cell
def _(q1):
    q1.feedback()
    return


@app.cell
def _(L):
    q2 = L.quiz(
        "In `try / except / else / finally`, which block ALWAYS runs?",
        ["else", "except", "finally"],
        answer="finally",
        why="`finally` runs whether an exception was raised or not.",
    )
    q2.ui
    return (q2,)


@app.cell
def _(q2):
    q2.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Writing bare `except:` that silently swallows every error",
                "catch the specific exception type, e.g. `except ValueError:`",
            ),
            (
                "Raising a generic `Exception('bad')` with no detail",
                "use a specific type like `ValueError` and include the bad value in the message",
            ),
            (
                "Putting too much code inside a single `try:` block",
                "wrap only the line(s) that can raise the expected exception",
            ),
            (
                "Forgetting `from err` when re-raising a new exception",
                "use `raise CustomError(...) from err` to keep the original traceback",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.09")
    return


if __name__ == "__main__":
    app.run()
