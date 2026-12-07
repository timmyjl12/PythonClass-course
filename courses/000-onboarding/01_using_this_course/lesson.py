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
    L.header("000.01")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## How this course works

    Every lesson follows the same loop:

    1. **Read and run the lesson.** You are reading one now. It is a *marimo notebook*: text and live Python
       code side by side.
    2. **Practise.** Most lessons come with exercises. `course start` copies a starter file into your own
       `workspace/` folder.
    3. **Check.** `course check` runs automatic tests on your answers and shows what passes and what does not.
    4. **Get unstuck.** `course hint` reveals one hint at a time. The reference answers are there too, but try
       first. You learn far more from being stuck for ten minutes than from reading an answer.

    Everything is driven by one command, `course`, run through `uv`:

    | You want to… | Type this in a terminal |
    |---|---|
    | see what to do next | `uv run course next` |
    | open a lesson and set up its exercises | `uv run course start 101.04` |
    | check your answers | `uv run course check 101.04` |
    | get a hint | `uv run course hint 101.04` |
    | mark a reading lesson as done | `uv run course done 000.01` |
    | see your progress | `uv run course progress` |
    | check your setup | `uv run course doctor` |
    | just pick from a menu | `uv run course` |
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## What is a marimo notebook?

    A notebook mixes **cells** of text and code. marimo is a modern notebook with one superpower: it is
    **reactive**. When you change a cell, every cell that depends on it re-runs automatically, so what you
    see is never out of date.

    Try it. Move the slider below. The cell after it uses the slider's value and updates by itself.
    """)
    return


@app.cell
def _(mo):
    n_orders = mo.ui.slider(1, 10, value=3, label="How many orders to show?", show_value=True)
    n_orders
    return (n_orders,)


@app.cell
def _(data, n_orders):
    orders = data.load("orders")
    orders[["order_id", "order_date", "channel", "order_total"]].head(n_orders.value)
    return (orders,)


@app.cell
def _(mo):
    mo.md(r"""
    That table is real (fictional) data. The whole course uses **Harbor Goods Co.**, an invented home-and-outdoor
    retailer with stores, an online shop, customers, products, orders, returns and website clicks. You will
    keep meeting the same tables, so by the end you will know this business well.
    """)
    return


@app.cell
def _(data):
    data.describe().groupby("table").size().rename("columns").to_frame()
    return


@app.cell
def _(L):
    L.callout(
        "Tip",
        "Three marimo rules worth knowing now:\n\n"
        "1. A name can only be **defined in one cell**. To reuse a throwaway name, start it with `_` (like `_tmp`).\n"
        "2. **Order on the page does not matter.** marimo works out which cell needs which.\n"
        "3. Press **Ctrl/Cmd + Enter** to run a cell. Run the whole notebook with the ▶ button at the bottom right.",
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Prefer Jupyter?

    Every lesson can also open in Jupyter: `uv run course start 101.04 --jupyter`. The exercises and checks
    work exactly the same. marimo is the default because it is reactive and its files are plain Python, which
    makes changes easy to review in git.

    ## Prefer reading in a browser?

    The course website shows every lesson with its output. Build it locally with `uv run course build site` and
    open `build/site/index.html`.
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "You finished the exercises for lesson 101.04. How do you find out whether they are right?",
        ["Ask a colleague", "uv run course check 101.04", "uv run course hint 101.04"],
        answer="uv run course check 101.04",
        why="`course check` runs the automatic tests and marks the lesson complete when they all pass.",
    )
    q.ui
    return (q,)


@app.cell
def _(q):
    q.feedback()
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The tracks

    | Track | What you will be able to do |
    |---|---|
    | **000 Onboarding** | use the course, your tools, git, and read error messages |
    | **101 Fundamentals** | write, test and debug real Python programs, and build an Excel report |
    | **102 Data & Intermediate** | clean, analyse, chart and forecast data, and build tools, APIs and apps |
    | **103 Spark & Databricks** | process millions of rows with PySpark and Delta Lake |
    | **104 Production & AI** | package, test, ship and serve Python, and build with LLMs responsibly |
    """)
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Copying the answer from solutions.py straight away",
                "struggle for 10 minutes and use `course hint` first",
            ),
            (
                "Editing the lesson's own exercises.py",
                "edit your copy in `workspace/`. `course start` creates it",
            ),
            (
                "Running `python` or `pip` directly",
                "use `uv run …` so the course's own environment is used",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("000.01")
    return


if __name__ == "__main__":
    app.run()
