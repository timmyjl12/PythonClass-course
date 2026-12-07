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
    L.header("104.04")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## What is Continuous Integration (CI)?

    **Continuous Integration** runs your linter, formatter check, and test suite automatically
    on a clean cloud machine every time someone pushes code or opens a pull request.

    If it only works on your laptop, CI catches it before it reaches `main`.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Anatomy of a GitHub Actions workflow

    Workflows live in `.github/workflows/*.yml`. Every workflow has three parts:

    - **`on`**: triggers (`push`, `pull_request`, `schedule`, `workflow_dispatch`).
    - **`jobs`**: groups of steps assigned to a **runner**, a machine like `ubuntu-latest`.
      Independent jobs can run in parallel; `needs` makes one wait for another.
    - **`steps`**: commands (`run:`) or reusable actions (`uses: actions/checkout@v4`) inside a job.

    Read this course's `.github/workflows/ci.yml` with PyYAML. `BaseLoader` keeps YAML scalar
    values as strings. With `safe_load`, unquoted `on` may turn into the boolean key `True`
    because of YAML 1.1 rules. Quote `'on'` in your own YAML if you plan to read it with `safe_load`.
    """)
    return


@app.cell
def _():
    import yaml

    from pyclass.paths import repo_root

    _file = repo_root() / ".github" / "workflows" / "ci.yml"
    workflow = yaml.load(_file.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    print("Workflow:", workflow["name"])
    print("Triggers:", list(workflow["on"]))
    print("Framework matrix:", workflow["jobs"]["framework"]["strategy"]["matrix"])
    print("Lesson jobs wait for:", workflow["jobs"]["lessons"]["needs"])
    return (workflow,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Matrix builds

    A **matrix** runs the same job across every combination of dimensions—for example,
    2 operating systems × 2 Python versions = **4 parallel jobs**. Set `fail-fast: false`
    so one failure does not cancel the other combinations.

    Adjust the sliders below to see how fast a matrix grows.
    """)
    return


@app.cell
def _(mo):
    os_count = mo.ui.slider(1, 3, value=2, label="Operating systems", show_value=True)
    py_count = mo.ui.slider(1, 4, value=2, label="Python versions", show_value=True)
    mo.hstack([os_count, py_count])
    return os_count, py_count


@app.cell
def _(mo, os_count, py_count):
    _total = os_count.value * py_count.value
    mo.md(
        f"{os_count.value} OS × {py_count.value} Python versions = **{_total} CI jobs** per push."
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Caching, secrets, and required checks

    - **Caching** saves downloads for reuse. This workflow enables the uv cache but still runs `uv sync --locked`.
    - **Secrets** can be stored in GitHub's secret settings and referenced as `${{ secrets.MY_KEY }}`. Never print their values. Ordinary PRs from forks do not receive repository secrets.
    - **Required checks** are statuses that must pass before merging. Set these in branch protection or repository rulesets, not the workflow YAML.
    - **Concurrency** groups runs by ref. `cancel-in-progress: true` stops older runs in that group.
    """)
    return


@app.cell
def _(workflow):
    _steps = workflow["jobs"]["framework"]["steps"]
    _uv_setup = next(
        step for step in _steps if step.get("uses", "").startswith("astral-sh/setup-uv@")
    )
    print("Cache enabled:", _uv_setup["with"]["enable-cache"])
    print("Concurrency:", workflow["concurrency"])
    print("Framework checks:", [step["name"] for step in _steps if "name" in step])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Build YAML from Python

    Use a dictionary for mappings and a list for ordered steps. `safe_dump` turns those
    Python objects into YAML text. Read it back with `safe_load` to check it preserved the
    data. Here we serialize just the triggers and one job, without writing a workflow file.
    """)
    return


@app.cell
def _():
    import yaml as _yaml

    _config = {
        "name": "harbor-ci",
        "on": {"pull_request": None},
        "jobs": {
            "framework": {
                "runs-on": "ubuntu-latest",
                "steps": [{"uses": "actions/checkout@v4"}],
            },
        },
    }
    _text = _yaml.safe_dump(_config, sort_keys=False)
    print(_text)
    print("Round trip preserved config:", _yaml.safe_load(_text) == _config)
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "Why does `course-ci` use `uv sync --locked` in GitHub Actions?",
        [
            "It skips installing dev dependencies",
            "It fails if `uv.lock` needs to change instead of rewriting it",
            "It uploads the lockfile to PyPI",
        ],
        answer="It fails if `uv.lock` needs to change instead of rewriting it",
        why="This makes CI use the resolved versions in the committed lockfile.",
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
                "Writing `python: [3.10, 3.12]` unquoted in YAML",
                "YAML parses `3.10` as the float `3.1`! Always quote version strings: `['3.10', '3.12']`.",
            ),
            (
                "Forgetting `actions/checkout@v4`",
                "A fresh runner starts with an empty directory; without checkout, there is no code to test.",
            ),
            (
                "Echoing `${{ secrets.TOKEN }}` in a debug step",
                "Never print secrets or pass them to untrusted scripts.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("104.04")
    return


if __name__ == "__main__":
    app.run()
