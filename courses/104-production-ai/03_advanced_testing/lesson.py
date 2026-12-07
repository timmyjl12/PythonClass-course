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
    L.header("104.03")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Beyond basic `assert` statements

    Unit tests fail to help when they are slow, flaky, or repetitive. Four pytest patterns
    keep a large test suite fast and trustworthy:

    1. **Fixtures & scopes**: share setup (`tmp_path`, sample DataFrames) cleanly.
    2. **`@pytest.mark.parametrize`**: run one test function across many input/output pairs.
    3. **Mocks & test doubles**: replace network calls and system clocks so tests stay offline and deterministic.
    4. **Property-based testing (`hypothesis`)**: let the computer invent edge cases you forgot.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Fixtures and scopes

    A **fixture** is a function decorated with `@pytest.fixture` that prepares test data or
    temporary resources. Its `scope` controls how often it runs:

    - `function` (default): fresh per test — safest.
    - `module`: once per test file — good for read-only data.
    - `session`: once for the whole test run — good for expensive read-only fixtures.
    """)
    return


@app.cell
def _(data):
    import pytest

    @pytest.fixture(scope="module")
    def tiny_orders():
        return data.load("orders", size="tiny")

    def check_order_ids(orders):
        assert orders["order_id"].is_unique

    def test_order_ids(tiny_orders):
        check_order_ids(tiny_orders)

    # Pytest supplies the named fixture when it runs test_order_ids.
    # The notebook supplies the table directly without invoking pytest.
    test_order_ids(data.load("orders", size="tiny"))
    print("The tiny order IDs are unique.")
    return (pytest,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Reuse a test with parametrization

    `@pytest.mark.parametrize` runs one test with each row of an input/expected table.
    Include values just below and at a boundary. Here the shipping cutoff is 17:00 UTC.
    """)
    return


@app.cell
def _(pytest):
    def cutoff_passed(hour: int) -> bool:
        return hour >= 17

    cases = [(16, False), (17, True), (18, True)]

    @pytest.mark.parametrize(("hour", "expected"), cases)
    def test_cutoff(hour, expected):
        assert cutoff_passed(hour) is expected

    for _hour, _expected in cases:
        test_cutoff(_hour, _expected)
        print(_hour, "→", _expected)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Mocking external calls with `unittest.mock`

    Production code talks to APIs, databases, and filesystems. In unit tests, inject a
    callable or use `unittest.mock.Mock(side_effect=[...])` so you can test retries and
    failure paths in milliseconds without touching the network.
    """)
    return


@app.cell
def _():
    from unittest.mock import Mock

    flaky_api = Mock(side_effect=[TimeoutError("slow"), {"status": "ok"}])

    def fetch_with_retry(fn, url, attempts=3):
        for _ in range(attempts):
            try:
                return fn(url)
            except TimeoutError:
                continue
        raise RuntimeError("gave up")

    result = fetch_with_retry(flaky_api, "https://harbor.test/orders")
    print("result:", result, "calls:", flaky_api.call_count)
    return


@app.cell
def _(mo):
    mo.md(r"""
    `monkeypatch` temporarily replaces something the code already looks up, such as an
    environment variable. Pytest restores it after the test. Unlike `Mock`, a patch by
    itself does not record calls. Here a context manager gives the notebook the same cleanup.
    """)
    return


@app.cell
def _(pytest):
    import os

    with pytest.MonkeyPatch.context() as _patch:
        _patch.setenv("HARBOR_TEST_CHANNEL", "web")
        print("Test channel:", os.environ["HARBOR_TEST_CHANNEL"])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Test doubles for time

    Code that calls `datetime.now()` directly is hard to test because the answer changes every
    second. Instead, accept `now` as a parameter (dependency injection) and freeze it in tests.
    """)
    return


@app.cell
def _():
    from datetime import UTC, datetime

    def order_cutoff_passed(*, now: datetime) -> bool:
        return now.hour >= 17

    morning = datetime(2026, 3, 10, 9, 0, tzinfo=UTC)
    evening = datetime(2026, 3, 10, 18, 0, tzinfo=UTC)
    print("9am passed?", order_cutoff_passed(now=morning))
    print("6pm passed?", order_cutoff_passed(now=evening))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Property-based testing with Hypothesis

    Instead of hand-picking 3 examples, **property-based testing** checks a rule that must
    hold for *all* generated inputs—for example, "normalising a SKU twice gives the same
    result as normalising it once" (idempotence).

    Choose how many examples to generate below.
    """)
    return


@app.cell
def _(mo):
    num_examples = mo.ui.slider(
        10, 100, step=10, value=30, label="Hypothesis examples", show_value=True
    )
    num_examples
    return (num_examples,)


@app.cell
def _(mo, num_examples):
    import re

    from hypothesis import given, settings
    from hypothesis import strategies as st

    def _norm(s: str) -> str:
        return re.sub(r"[\s_-]+", "-", s.strip().upper()).strip("-")

    _seen = []

    @settings(max_examples=num_examples.value, derandomize=True, database=None)
    @given(st.text(alphabet="abc123 _-", max_size=12))
    def _check(raw: str) -> None:
        once = _norm(f" H_{raw}-9 ")
        assert _norm(once) == once
        _seen.append(once)

    _check()
    mo.md(f"Ran **{len(_seen)}** generated examples. Normalising twice gave the same result.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Coverage

    **Line coverage** measures which lines ran during your tests, not whether they checked
    the right results. Ask for branch coverage too: it shows whether you ran both sides of
    a decision. Below is the command you can run locally, not a command the notebook runs.
    """)
    return


@app.cell
def _():
    print('uv run pytest -m "not slow" --cov=src/pyclass --cov-branch --cov-report=term-missing')
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "What does a property-based test (Hypothesis) check?",
        [
            "Only the exact 3 inputs you hard-coded",
            "An invariant that must hold across many automatically generated inputs",
            "Whether your code has 100% line coverage",
        ],
        answer="An invariant that must hold across many automatically generated inputs",
        why="Hypothesis generates diverse inputs and tries to simplify any failing example.",
    )
    q1.ui
    return (q1,)


@app.cell
def _(q1):
    q1.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Calling `time.sleep()` inside retry unit tests",
                "Inject the sleep function or test retry count with a mock so tests finish in milliseconds.",
            ),
            (
                "Mutating a `module`-scoped fixture inside one test",
                "Use `function` scope for mutable data, or return a fresh copy.",
            ),
            (
                "Mocking so much that you only test the mock",
                "Mock the boundary (HTTP/clock), not the business logic you are trying to verify.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("104.03")
    return


if __name__ == "__main__":
    app.run()
