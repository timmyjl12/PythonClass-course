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
    L.header("101.10")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why modules?

    A **module** is just a `.py` file containing Python code. Splitting code into modules lets you:

    - Reuse helpers across many scripts instead of copy-pasting.
    - Keep each file short and focused on one job.
    - Borrow battle-tested tools from Python's **standard library** and third-party **packages**.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Three ways to import

    1. `import math` — brings in the whole module; you write `math.sqrt(9)`.
    2. `from math import sqrt` — brings in one name; you write `sqrt(9)`.
    3. `import statistics as stats` — gives a module a shorter local nickname (an **alias**).
    """)
    return


@app.cell
def _(data):
    import math
    import statistics as stats
    from math import sqrt

    _prices = data.load("products", size="tiny")["list_price"].tolist()
    print(f"Round {_prices[0]} up:", math.ceil(_prices[0]))
    print("sqrt(16):", sqrt(16))
    print("mean price:", round(stats.mean(_prices), 2))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The standard library

    Python ships with "batteries included": hundreds of built-in modules for files (`pathlib`),
    dates (`datetime`), JSON (`json`), CSV (`csv`), maths (`math`), and more.
    You can inspect the full list in `sys.stdlib_module_names`.
    """)
    return


@app.cell
def _():
    import sys

    _stdlib = sorted(sys.stdlib_module_names)
    print("Total stdlib modules:", len(_stdlib))
    print("First 10:", _stdlib[:10])
    print("Is 'pathlib' in stdlib?", "pathlib" in sys.stdlib_module_names)
    print("Is 'pytest' in stdlib?", "pytest" in sys.stdlib_module_names)
    return (sys,)


@app.cell
def _(mo):
    mo.md(r"""
    ### Explore a module's public names

    `dir(module)` lists every name defined in a module. Names starting with `_` are private or
    internal (like `__name__` and `__file__`). Pick a module below to see its public names.
    """)
    return


@app.cell
def _(mo):
    mod_picker = mo.ui.dropdown(
        options=["math", "json", "csv", "statistics", "pathlib"],
        value="json",
        label="Inspect module",
    )
    mod_picker
    return (mod_picker,)


@app.cell
def _(mo, mod_picker):
    import importlib.util

    _mod = importlib.import_module(mod_picker.value)
    _public = sorted(n for n in dir(_mod) if not n.startswith("_"))
    mo.md(f"`{mod_picker.value}` has **{len(_public)}** public names. First 12: `{_public[:12]}`")
    return (importlib,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Making your own module & `if __name__ == "__main__"`

    Every Python file has a built-in variable called `__name__`:

    - When you **run** the file directly (`python pricing.py`), `__name__` is `"__main__"`.
    - When you **import** the file from elsewhere, `__name__` is the module's name (`"pricing"`).

    Putting test/demo code inside `if __name__ == "__main__":` means it runs when you execute the
    file, but stays quiet when another file imports it.

    Let's write a tiny Harbor Goods pricing module into a **temporary directory** (so we never
    clutter the repo) and load it directly by path with `importlib.util`. First make a module
    specification (loading instructions), then make a module object and execute the file in it.
    Only load a file you trust: this runs its top-level code.
    """)
    return


@app.cell
def _(importlib):
    import runpy
    import tempfile
    from pathlib import Path

    _source = '''"""Harbor Goods pricing helpers."""

FREE_SHIPPING_MIN = 50.0
SHIPPING_FEE = 5.99

def shipping_cost(subtotal: float) -> float:
    return 0.0 if subtotal >= FREE_SHIPPING_MIN else SHIPPING_FEE

if __name__ == "__main__":
    print("Running pricing.py directly!")
'''

    with tempfile.TemporaryDirectory() as _tmp:
        _mod_path = Path(_tmp) / "pricing.py"
        _mod_path.write_text(_source, encoding="utf-8")

        _spec = importlib.util.spec_from_file_location("pricing", _mod_path)
        assert _spec is not None and _spec.loader is not None
        _pricing = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_pricing)

        print("Loaded module __name__:", _pricing.__name__)
        print("Shipping for $30:", _pricing.shipping_cost(30.0))
        print("Shipping for $75:", _pricing.shipping_cost(75.0))

        # Run the same file as a script to see the guarded print.
        runpy.run_path(str(_mod_path), run_name="__main__")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Packages and `__init__.py`

    A **package** is a folder that contains modules (and usually an `__init__.py` file).
    For example, this course's helper library lives in `src/pyclass/`:

    ```
    src/pyclass/
        __init__.py
        lesson.py       # imported as: from pyclass import lesson
        data/
            __init__.py # imported as: from pyclass import data
    ```

    For a regular package, `__init__.py` marks the folder as a package. It runs the first time
    you import the package and can list the names you want users to call.
    """)
    return


@app.cell
def _(data):
    import pyclass

    print("Package:", pyclass.__name__)
    print("Subpackage:", data.__name__)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `sys.path`, `pyproject.toml`, and `uv run`

    For ordinary top-level imports, Python searches the entries in `sys.path` in order.
    If Python can't find the requested module, you get `ModuleNotFoundError`.

    - **`pyproject.toml`** stores project settings, including supported Python versions and dependencies
      (the packages your code needs).
    - In your own project, **`uv add rich`** adds the third-party package Rich as a dependency and
      makes it available to import. Don't run that command in this course repo.
    - **`uv run python pricing.py`** runs the script in the project's **virtual environment**,
      the Python setup that keeps this project's packages separate from other projects.
    """)
    return


@app.cell
def _(sys):
    import tomllib
    from pathlib import Path as _Path

    _settings = tomllib.loads("""
    [project]
    name = "harbor-pricing"
    requires-python = ">=3.12"
    dependencies = ["rich"]
    """)
    print("Example dependency list:", _settings["project"]["dependencies"])
    print("First search entries (folder names only):", [_Path(p).name for p in sys.path[:4]])
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "What is `__name__` inside `pricing.py` when another script runs `import pricing`?",
        ['"__main__"', '"pricing"', '"pricing.py"'],
        answer='"pricing"',
        why="`__name__` is `'__main__'` only when the file is run directly; when imported, it is the module name.",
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
        "Which tool checks whether a module can be imported WITHOUT actually executing it?",
        ["importlib.import_module", "importlib.util.find_spec", "dir"],
        answer="importlib.util.find_spec",
        why="`find_spec` locates the requested module without executing it. For a dotted name it may import the parent package.",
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
                "Naming your script `json.py` or `math.py`",
                "your file shadows the standard library! Pick a descriptive name like `parse_json.py`",
            ),
            (
                "Using `from math import *`",
                "wildcard imports hide where names come from and can overwrite variables silently",
            ),
            (
                "Running `python script.py` instead of `uv run python script.py`",
                "the system Python may not have the project's packages installed",
            ),
            (
                "Putting print/demo code at the top level of a reusable module",
                "wrap it in `if __name__ == '__main__':` so importing stays quiet",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.10")
    return


if __name__ == "__main__":
    app.run()
