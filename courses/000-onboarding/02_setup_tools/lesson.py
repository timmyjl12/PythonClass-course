import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import platform
    import sys

    import marimo as mo
    import pandas as pd

    from pyclass import doctor
    from pyclass import lesson as L

    return L, doctor, mo, pd, platform, sys


@app.cell
def _(L):
    L.header("000.02")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why we use `uv`

    Python projects need two things: the **Python interpreter** itself, and **packages** (libraries other
    people wrote, like `pandas` or `marimo`).

    Historically, people had to install Python from one website, create a virtual environment with `venv`,
    and install packages with `pip`. That often led to version mismatches between laptops.

    **`uv`** replaces all of that with one fast tool. It downloads the exact Python version the course
    expects, builds an isolated environment, and installs every package in seconds.
    """)
    return


@app.cell
def _(platform, sys):
    print("Python version:", sys.version.split()[0])
    from pathlib import Path as _Path

    # Show only the end of the path (e.g. …/.venv/Scripts/python.exe): enough to see it is a virtual environment,
    # without printing your user name or folder layout.
    _exe = _Path(sys.executable)
    print("Executable:", "…/" + "/".join(_exe.parts[-3:]))
    print("Platform:", platform.system(), platform.release())
    return


@app.cell
def _(mo):
    mo.md(r"""
    Notice that `Executable` points inside a `.venv` folder in this repository. That is your **virtual
    environment** — a private copy of Python and packages just for this course, so nothing here can break
    other Python projects on your machine.

    ## The four files and commands you will see

    | Item | What it is |
    |---|---|
    | `pyproject.toml` | The project's shopping list: Python version and required packages |
    | `uv.lock` | The **lock file**: exact versions of every package (and their dependencies) so everyone gets the same setup |
    | `.venv/` | The local virtual environment folder created by `uv` (never committed to git) |
    | `uv sync` | Reads `uv.lock` and updates `.venv/` to match |
    | `uv run <cmd>` | Runs a command *inside* `.venv/` without you having to activate it |
    """)
    return


@app.cell
def _(L):
    L.callout(
        "Tip",
        "Always prefix course commands with `uv run` — for example `uv run course next` or `uv run pytest`. "
        "That guarantees you are using the `.venv` Python, not a stray system Python.",
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## VS Code, extensions, and the terminal

    We recommend **VS Code** as your editor. Once you open this repository folder in VS Code, install
    two extensions from the Extensions panel (`Ctrl+Shift+X` on Windows/Linux, `Cmd+Shift+X` on macOS):

    1. **Python** (by Microsoft) — syntax highlighting, autocomplete, and running `.py` files.
    2. **marimo** (by marimo) — opens `lesson.py` files as interactive notebooks right inside VS Code.
    3. **Jupyter** (optional, by Microsoft) — only needed if you prefer `course start ... --jupyter`.

    ### Opening a terminal in VS Code

    Press **`Ctrl + ~`** (the backtick key above `Tab`) or go to **Terminal -> New Terminal** in the top menu.
    The terminal opens in the repository root, ready for `uv run course ...` commands.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Windows notes: PowerShell, execution policy, and PATH

    On Windows, VS Code opens **PowerShell** by default (not the older `cmd.exe`). A few things to know:

    - **Execution policy:** If PowerShell refuses to run a script with *"running scripts is disabled on this system"*,
      you have two easy options:
      1. Use `uv run ...` instead of activating `.venv` manually — `uv run` does not need a PowerShell activation script.
      2. Or allow local scripts for your user once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
    - **PATH:** If `uv` or `git` says *"not recognized"* right after installing, **close and reopen** your terminal
      (or VS Code) so Windows reloads your `PATH` environment variable.
    - **Forward slashes work too:** In Python code and most PowerShell commands, `courses/000-onboarding` works
      just as well as backslashes.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Live check: `course doctor`

    Whenever something feels off with your setup, run `uv run course doctor` in your terminal.
    Below is a live run of the exact same checks inside this notebook.
    """)
    return


@app.cell
def _(doctor, pd):
    _checks = doctor.run_all()
    doctor_table = pd.DataFrame(
        [
            {
                "check": c.name,
                "status": "OK" if c.ok else "MISSING",
                "detail": c.detail,
                "fix": "" if c.ok else c.fix,
            }
            for c in _checks
        ]
    )
    doctor_table
    return (doctor_table,)


@app.cell
def _(mo):
    mo.md(r"""
    ### What each check means

    | Check | Required for | Notes |
    |---|---|---|
    | `python`, `uv`, `git` | Everything | Core tools on your PATH |
    | `group:core`, `group:data`, `group:web` | Tracks 000, 101, 102 | Installed by `uv sync` |
    | `group:spark`, `service:java` | Track 103 only | Optional until you reach Spark |
    | `group:ai`, `service:llm` | Track 104 only | Lessons work offline with a mock LLM too |
    | `service:docker`, `service:postgres` | Optional live labs | Skipped cleanly if not installed |
    | `data:tiny` | All exercises & tests | Committed sample data for Harbor Goods |
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "Why does this repository include a `uv.lock` file?",
        [
            "To lock your VS Code window so you cannot edit files",
            "So every learner gets the exact same package versions",
            "To store your passwords",
        ],
        answer="So every learner gets the exact same package versions",
        why="A lock file pins exact versions of every dependency, preventing 'works on my machine' bugs.",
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
                "Installing packages with `pip install ...`",
                "use `uv sync` so your environment matches `uv.lock`",
            ),
            (
                "Running `python` instead of `uv run python`",
                "`uv run` uses `.venv` automatically without activation",
            ),
            (
                "Not restarting the terminal after installing `uv` or `git`",
                "close and reopen VS Code so Windows picks up the updated PATH",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("000.02")
    return


if __name__ == "__main__":
    app.run()
