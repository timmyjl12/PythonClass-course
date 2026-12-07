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
    L.header("101.14")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Turn an expectation into a test

    A **test** runs your code with a known input and checks the result. At Harbor Goods, web
    orders under $50 pay $5.99 for shipping. A $50 order should ship free. Put that boundary
    in a test so you can check it after every change.

    pytest is a **test runner**: it finds files named `test_*.py` and calls functions named
    `test_*`. A failing `assert` reports what went wrong. Use three steps:

    1. **Arrange** the input and expected answer.
    2. **Act** by calling the function.
    3. **Assert** the result matches the expectation.
    """)
    return


@app.cell
def _():
    boundary_test = """from shipping import shipping_cost


def test_free_shipping_starts_at_50():
    subtotal = 50.0                  # Arrange
    fee = shipping_cost(subtotal)    # Act
    assert fee == 0.0                # Assert
"""
    print(boundary_test)
    return (boundary_test,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Red: watch the test fail for the right reason

    In **test-driven development (TDD)** you start with a test that fails. This step is called
    *red*. Below, `>` instead of `>=` makes the implementation charge shipping at exactly $50.
    We run pytest in a fresh temporary project using the same Python as this notebook
    (`sys.executable`). `-m pytest` runs the installed package, and `-q` gives shorter output.
    The subprocess runs separately, so the failed test doesn't stop the lesson.
    """)
    return


@app.cell
def _():
    import os
    import subprocess
    import sys
    from pathlib import Path
    from tempfile import TemporaryDirectory

    def run_project(source: str, tests: str) -> None:
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "shipping.py").write_text(source, encoding="utf-8")
            (root / "test_shipping.py").write_text(tests, encoding="utf-8")
            (root / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
            # Do not pick up optional plugins or flags from the host project.
            env = {
                **os.environ,
                "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
                "PYTEST_ADDOPTS": "",
                "PYTEST_PLUGINS": "",
            }
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "pytest", "-q", "--color=no", "--basetemp=tmp"],
                    cwd=root,
                    env=env,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=20,
                    check=False,
                )
            except (OSError, subprocess.TimeoutExpired) as error:
                print("Could not complete pytest:", error)
            else:
                print(result.stdout)
                if result.stderr:
                    print(result.stderr)
                print("Exit code:", result.returncode)

    return (run_project,)


@app.cell
def _(boundary_test, run_project):
    buggy_shipping = """def shipping_cost(subtotal: float) -> float:
    return 0.0 if subtotal > 50 else 5.99
"""
    run_project(buggy_shipping, boundary_test)
    return (buggy_shipping,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Green: fix the behavior, not the expectation

    Look for `assert 5.99 == 0.0` above. pytest shows the values it compared, not just
    `AssertionError`. This is **assertion introspection**. Change `>` to `>=` and run the
    *same* test. A passing test is *green* (exit code 0). Now you can **refactor**, or improve
    the code's structure without changing its behavior, and confirm it stays green.
    """)
    return


@app.cell
def _(boundary_test, buggy_shipping, run_project):
    fixed_shipping = buggy_shipping.replace("> 50", ">= 50")
    print(fixed_shipping)
    run_project(fixed_shipping, boundary_test)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Add cases for errors, decimals, and files

    - `pytest.raises(ValueError)` checks that code inside a `with` block rejects an input.
    - `pytest.approx(expected)` allows tiny floating-point differences in a number.
    - `@pytest.mark.parametrize` runs the same test once per input/expected pair. Test the
      threshold and values on both sides so an always-free shipping function cannot pass.
    - A **fixture** supplies something a test needs. Request `tmp_path` by naming it as a
      parameter. pytest gives that test its own temporary directory as a `Path`.
    """)
    return


@app.cell
def _(boundary_test, run_project):
    _shipping = """FREE_SHIPPING_MIN = 50.0
STANDARD_FEE = 5.99


def shipping_cost(subtotal: float) -> float:
    if subtotal < 0:
        raise ValueError("subtotal cannot be negative")
    return 0.0 if subtotal >= FREE_SHIPPING_MIN else STANDARD_FEE
"""
    _extra_tests = """

import pytest


def test_negative_subtotal():
    with pytest.raises(ValueError, match="subtotal"):
        shipping_cost(-1.0)


@pytest.mark.parametrize(
    ("subtotal", "expected"), [(49.99, 5.99), (50.0, 0.0), (50.01, 0.0)]
)
def test_fee(subtotal, expected):
    assert shipping_cost(subtotal) == pytest.approx(expected)


def test_fee_from_file(tmp_path):
    subtotal_file = tmp_path / "subtotal.txt"
    subtotal_file.write_text("32.00", encoding="utf-8")
    subtotal = float(subtotal_file.read_text(encoding="utf-8"))
    assert shipping_cost(subtotal) == pytest.approx(5.99)
"""
    run_project(_shipping, boundary_test + _extra_tests)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The course checks your work the same way

    `uv run course check 101.14` runs pytest against your workspace answers. Each grader test
    gets an `ex` fixture: a reference to the module with your functions. For example,
    `ex.is_valid_sku(sku)` calls *your* function. When authors verify a lesson, the same tests
    must pass with the solution and fail with the empty starter. A test that already passes
    with a stub is not checking the answer.
    """)
    return


@app.cell
def _(data):
    _sku = data.load("products", size="tiny").iloc[0]["sku"]
    print("One real input the grader can use:", _sku)
    print(f"An expectation to test: assert ex.is_valid_sku({_sku!r}) is True")
    return


@app.cell
def _(L):
    q = L.quiz(
        "Which input catches a bug that makes shipping free only above $50?",
        ["$49.99", "$50.00", "$50.01"],
        answer="$50.00",
        why="Exactly $50 is where the intended >= behavior and the buggy > behavior differ.",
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
            ("Trying only the usual input", "include a boundary and an invalid value"),
            ("Printing the result as a test", "assert the result so pytest can report a failure"),
            ("Writing a fixed file in your repository", "request `tmp_path` and write there"),
            (
                "Changing the expected result to get green",
                "fix the implementation if the expectation is correct",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.14")
    return


if __name__ == "__main__":
    app.run()
