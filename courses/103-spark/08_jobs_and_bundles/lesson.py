import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import yaml

    from pyclass import lesson as L

    return L, mo, yaml


@app.cell
def _(L):
    L.header("103.08")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## From notebooks to repeatable production jobs

    Running a notebook by hand works during exploration, but production pipelines must run on a schedule,
    retry on transient failures, and deploy cleanly from `dev` to `prod` through Git.

    Databricks solves this with two building blocks:
    - **Lakeflow Jobs (Databricks Jobs)** — a directed acyclic graph (**DAG**) of tasks (Python scripts,
      notebooks, SQL, or pipelines) with dependencies, parameters, retries, and schedules.
    - **Databricks Asset Bundles (DABs)** — an infrastructure-as-code project described in a single
      `databricks.yml` file so jobs, pipelines, and environments live in version control.

    Because `databricks.yml` is plain YAML, we can build, inspect, and validate bundle configurations
    right here with `pyyaml` — no live workspace required.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Anatomy of `databricks.yml`

    Every Asset Bundle has four main sections:
    1. `bundle` — the project name.
    2. `variables` — parameterised values (such as `catalog` or `schema`) with defaults.
    3. `resources` — the jobs, pipelines, and schemas to deploy.
    4. `targets` — named environments (`dev`, `prod`) that override variables and deployment mode.
    """)
    return


@app.cell
def _(yaml):
    sample_yaml = """
    bundle:
      name: harbor_goods_etl

    variables:
      catalog:
        default: harbor_dev
      schema:
        default: analytics

    resources:
      jobs:
        daily_medallion:
          name: "[${bundle.target}] Harbor Daily Medallion"
          tasks:
            - task_key: bronze_ingest
              spark_python_task:
                python_file: src/bronze.py
            - task_key: silver_clean
              depends_on:
                - task_key: bronze_ingest
              spark_python_task:
                python_file: src/silver.py
            - task_key: gold_sales
              depends_on:
                - task_key: silver_clean
              spark_python_task:
                python_file: src/gold.py

    targets:
      dev:
        mode: development
        default: true
      prod:
        mode: production
        variables:
          catalog: harbor_prod
    """
    bundle = yaml.safe_load(sample_yaml)
    print("Bundle name:", bundle["bundle"]["name"])
    print("Jobs:", list(bundle["resources"]["jobs"].keys()))
    print("Targets:", list(bundle["targets"].keys()))
    return (bundle,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Task dependencies (the Job DAG)

    Each task in `resources.jobs.<job>.tasks` has a unique `task_key` and an optional `depends_on` list.
    Databricks runs tasks in topological order and runs independent tasks in parallel.
    """)
    return


@app.cell
def _(bundle):
    _tasks = bundle["resources"]["jobs"]["daily_medallion"]["tasks"]
    for _t in _tasks:
        _deps = [d["task_key"] for d in _t.get("depends_on", [])]
        print(f"{_t['task_key']:15s} -> depends_on={_deps or ['(start)']}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Environments, variables, and interactive target preview

    In `dev` mode (`mode: development`), DABs prefix job names with `[dev <user>]` and pause schedules so
    you never collide with production. In `prod` mode (`mode: production`), schedules run and target
    variables point to production catalogs.
    """)
    return


@app.cell
def _(bundle, mo):
    target_picker = mo.ui.dropdown(
        options=list(bundle["targets"].keys()),
        value="dev",
        label="Preview bundle target:",
    )
    target_picker
    return (target_picker,)


@app.cell
def _(bundle, target_picker):
    _t = target_picker.value
    _resolved = {k: v["default"] for k, v in bundle.get("variables", {}).items() if "default" in v}
    _resolved.update(bundle["targets"][_t].get("variables", {}))
    print(f"Target: {_t} (mode={bundle['targets'][_t]['mode']})")
    print("Resolved variables:", _resolved)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Local testing vs workspace CI/CD

    A healthy workflow tests business logic **locally** first, then validates and deploys the bundle via
    the Databricks CLI in CI:

    ```bash
    # 1. Fast unit tests locally (pytest + tiny Spark data)
    pytest

    # 2. Validate bundle YAML and variable substitution
    databricks bundle validate -t dev

    # 3. Deploy and run in dev
    databricks bundle deploy -t dev
    databricks bundle run daily_medallion -t dev

    # 4. On merge to main, CI deploys to prod
    databricks bundle deploy -t prod
    ```
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "What does `mode: development` do when you deploy a Databricks Asset Bundle to `dev`?",
        [
            "Deletes the production catalog",
            "Prefixes resource names for your user and pauses schedules so dev does not collide with prod",
            "Skips YAML validation",
            "Runs Spark locally on your laptop instead of Databricks",
        ],
        answer="Prefixes resource names for your user and pauses schedules so dev does not collide with prod",
        why="Development mode isolates your deployed jobs with a user prefix and paused schedules.",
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
                "Hardcoding catalog or schema names inside Python scripts",
                "Pass catalog and schema via bundle variables or job parameters so the same code runs in dev and prod.",
            ),
            (
                "Editing production jobs directly in the Databricks UI",
                "UI edits drift from Git and get overwritten on the next bundle deploy. Always change databricks.yml.",
            ),
            (
                "Skipping local unit tests and debugging only on remote clusters",
                "Test transformations locally with pytest on tiny data first; deploy to dev only when tests pass.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("103.08")
    return


if __name__ == "__main__":
    app.run()
