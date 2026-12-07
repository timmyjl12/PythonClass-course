import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import contextlib
    import io

    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, contextlib, data, io, mo


@app.cell
def _(L):
    L.header("101.01")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## What is a programming language?

    A computer only understands electrical switches — ones and zeros. A **programming language** is a
    human-readable way to write step-by-step instructions that the computer can translate and run.

    You have already written instructions like this in everyday life: a recipe, a checklist, or an Excel
    formula. Code is the same idea, just written in a strict grammar so the computer never has to guess.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why Python?

    Python has sat near or at the top of the TIOBE popularity index for years, and for good reasons:

    - **Readable.** Python looks close to plain English. You spend your energy on the problem, not on punctuation.
    - **Batteries included.** Python ships with a huge *standard library* — built-in tools for files, dates,
      math, CSVs, JSON, and more.
    - **Unmatched data ecosystem.** Almost every modern tool for spreadsheets, analytics, charts, machine
      learning, and AI speaks Python first.

    Where is Python used? Everywhere: automating repetitive office work, cleaning and analysing business data,
    building web APIs and dashboards, running big-data pipelines on Spark, and powering AI assistants.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Three ways to run Python

    You will meet three common ways to run Python code:

    | Way | What it is | Best for |
    |---|---|---|
    | **REPL** (`uv run python`) | Interactive prompt: type one line, see the result immediately | Quick experiments and checking syntax |
    | **Script** (`uv run python report.py`) | A `.py` file run from top to bottom | Repeatable jobs, tools, and production code |
    | **Notebook** (marimo or Jupyter) | Text, live code, and output mixed together in cells | Learning, exploring data, and sharing reports |

    Right now you are in a **marimo notebook**. Later in the course you will also write plain `.py` scripts.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Your first Python: `print()` and comments

    Two things you will see in almost every Python file:

    - `print(...)` displays text or values on screen.
    - Anything after a `#` on a line is a **comment**. Python ignores it; it is a note for humans.
    """)
    return


@app.cell
def _():
    # This is a comment — Python skips it.
    print("Hello from Harbor Goods Co.!")
    print("2 + 2 =", 2 + 2)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The Zen of Python

    Python has a famous built-in Easter egg: `import this` prints 19 short guiding principles called
    **The Zen of Python**, written by Tim Peters. Notice how much it cares about clarity and simplicity.
    """)
    return


@app.cell
def _(contextlib, io):
    _buf = io.StringIO()
    with contextlib.redirect_stdout(_buf):
        import this  # noqa: F401

    zen_text = _buf.getvalue()
    print(zen_text)
    return (zen_text,)


@app.cell
def _(L):
    L.callout(
        "Note",
        "Read those first four lines again: *Beautiful is better than ugly. Explicit is better than implicit. "
        "Simple is better than complex.* When you are unsure how to write something in Python, choose the "
        "clearer, simpler version.",
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## A first taste of real work

    You do not need to understand every word of the next cell yet — just see how little Python it takes to
    load a real table of Harbor Goods orders and summarise revenue by sales channel.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders")
    by_channel = orders.groupby("channel")["order_total"].sum().round(2)
    print(by_channel)
    return by_channel, orders


@app.cell
def _(mo):
    mo.md(r"""
    Three lines of code loaded a dataset, grouped every order by channel, and totalled the revenue.
    By the end of Track 102 you will be able to write and explain every piece of that — and much more.
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "Which way of running Python is best for a repeatable daily report that runs automatically?",
        ["The interactive REPL", "A plain .py script", "Typing into a comment"],
        answer="A plain .py script",
        why="A .py script runs cleanly from top to bottom and can be scheduled or run from the terminal.",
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
                "Forgetting quotes around text in print(hello)",
                'text needs quotes: `print("hello")`',
            ),
            (
                "Using Print() with a capital P",
                "Python is case-sensitive — it is always lowercase `print()`",
            ),
            (
                "Trying to memorise everything before writing code",
                "run small experiments often; even senior developers look things up daily",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.01")
    return


if __name__ == "__main__":
    app.run()
