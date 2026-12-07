import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import os
    import tempfile
    from pathlib import Path

    os.environ.setdefault("MLFLOW_ALLOW_FILE_STORE", "true")

    import marimo as mo
    import mlflow
    import numpy as np
    import pandas as pd
    from mlflow.models import infer_signature
    from sklearn.linear_model import LinearRegression

    from pyclass import data, llm
    from pyclass import lesson as L

    return L, LinearRegression, Path, data, infer_signature, llm, mlflow, mo, np, pd, tempfile


@app.cell
def _(L):
    L.header("104.10")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why track experiments?

    When you iterate on a model or a prompt, it is easy to lose track of which settings produced which score.
    **MLflow Tracking** records every **run** inside an **experiment**:

    - **Parameters**: inputs you chose (model type, window size, temperature, prompt version).
    - **Metrics**: numbers you measured (MAE, RMSE, accuracy, latency).
    - **Artifacts**: files produced by the run (charts, JSON reports, serialised models).

    In this lesson we point MLflow at a **local temporary directory** so nothing is written into the repository and everything works offline.
    """)
    return


@app.cell
def _(Path, mlflow, tempfile):
    tmp_dir = tempfile.TemporaryDirectory()
    tracking_uri = (Path(tmp_dir.name) / "mlruns").as_uri()
    mlflow.set_tracking_uri(tracking_uri)
    print("Tracking URI:", tracking_uri)
    return tmp_dir, tracking_uri


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Prepare a small Harbor monthly sales series

    We aggregate completed orders from the `tiny` dataset into monthly totals and hold out the last 6 months as a test split.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders", size="tiny")
    completed = orders[orders["status"] == "completed"].copy()
    monthly = completed.set_index("order_date")["net_sales"].resample("MS").sum()
    train = monthly.iloc[:-6]
    test = monthly.iloc[-6:]
    print(f"Total months: {len(monthly)} | train: {len(train)} | test: {len(test)}")
    return monthly, test, train


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Log parameters, metrics, and a fitted model

    Compare a moving-average baseline (window = 2, 3, or 6 months) with the linear trend
    from 102.10. For the latter, use the month number to predict monthly sales. Fit on the
    training months only and score each forecast on the same six held-out months. **MAE**
    is mean absolute error; **RMSE** is root mean squared error. Lower is better for both.

    Log the fitted trend model and its input/output signature, then reload it from the
    local store and check that its predictions match. We supply model requirements directly
    to skip automatic dependency inference.
    """)
    return


@app.cell
def _(LinearRegression, infer_signature, mlflow, np, test, tmp_dir, train, tracking_uri):
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment("harbor-forecast")

    # Retain the temporary store for as long as this notebook uses it.
    _ = tmp_dir
    logged_ids = []
    for _window in (2, 3, 6):
        _pred = float(train.tail(_window).mean())
        _errors = test.values - _pred
        _mae = float(np.mean(np.abs(_errors)))
        _rmse = float(np.sqrt(np.mean(_errors**2)))

        with mlflow.start_run(run_name=f"ma-{_window}") as _run:
            mlflow.log_params({"model": "moving_average", "window": _window})
            mlflow.log_metrics({"mae": round(_mae, 2), "rmse": round(_rmse, 2)})
            logged_ids.append(_run.info.run_id)

    _x_train = np.arange(len(train)).reshape(-1, 1)
    _x_test = np.arange(len(train), len(train) + len(test)).reshape(-1, 1)
    _trend = LinearRegression().fit(_x_train, train)
    _forecast = _trend.predict(_x_test)
    _errors = test.to_numpy() - _forecast
    with mlflow.start_run(run_name="linear-trend") as _run:
        mlflow.log_params({"model": "linear_trend", "feature": "month_index"})
        mlflow.log_metrics({"mae": np.abs(_errors).mean(), "rmse": np.sqrt((_errors**2).mean())})
        _model_info = mlflow.sklearn.log_model(
            _trend,
            name="linear-trend",
            signature=infer_signature(_x_test, _forecast),
            serialization_format="skops",
            pip_requirements=mlflow.sklearn.get_default_pip_requirements(include_skops=True),
        )
        logged_ids.append(_run.info.run_id)

    _reloaded = mlflow.sklearn.load_model(_model_info.model_uri)
    print(f"Logged {len(logged_ids)} runs.")
    print("Reloaded model predictions match:", np.allclose(_forecast, _reloaded.predict(_x_test)))
    return (logged_ids,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Compare runs programmatically

    `mlflow.search_runs(...)` returns a pandas DataFrame of all runs in an experiment, sorted by any metric.
    """)
    return


@app.cell
def _(logged_ids, mlflow, tracking_uri):
    _ = logged_ids
    mlflow.set_tracking_uri(tracking_uri)
    runs_df = mlflow.search_runs(
        experiment_names=["harbor-forecast"],
        order_by=["metrics.mae ASC"],
    )
    runs_df[["tags.mlflow.runName", "params.model", "metrics.mae", "metrics.rmse"]]
    return (runs_df,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Interactive metric selector

    Pick a metric to inspect the winning run from the experiment.
    """)
    return


@app.cell
def _(mo):
    metric_picker = mo.ui.dropdown(options=["mae", "rmse"], value="mae", label="Rank by metric")
    metric_picker
    return (metric_picker,)


@app.cell
def _(metric_picker, runs_df):
    _col = f"metrics.{metric_picker.value}"
    _best = runs_df.sort_values(_col, ascending=True).iloc[0]
    print(
        f"Best by {metric_picker.value}: {_best['tags.mlflow.runName']} "
        f"({metric_picker.value}={_best[_col]:.2f})"
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · GenAI tracing and evaluation concepts

    The same tracking mindset applies to LLM apps:

    - **Trace**: records each step of an LLM call (prompt, retrieved chunks, tool calls, latency, token counts).
    - **Evaluation dataset**: a small list of `(question, reference_answer)` pairs.
    - **Scorers**: deterministic checks (`exact_match`, `contains`) or rubric-based graders logged as MLflow metrics so you can compare prompt v1 vs prompt v2.
    """)
    return


@app.cell
def _(llm, mlflow, tracking_uri):
    _client = llm.MockLLM()
    _cases = [
        ("Summarise: net sales $1,200 and 10 orders", "$1,200"),
        ("Hello!", "mock"),
    ]
    _preds = [_client.chat([{"role": "user", "content": q}]).content for q, _ in _cases]
    _refs = [ref for _, ref in _cases]
    _contains = sum(r.lower() in p.lower() for p, r in zip(_preds, _refs, strict=False)) / len(
        _refs
    )

    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment("harbor-genai-eval")
    with mlflow.start_run(run_name="prompt-v1"):
        mlflow.log_params({"model": _client.name, "prompt_version": "v1"})
        mlflow.log_metric("contains_rate", _contains)
    print(f"Logged GenAI eval run: contains_rate={_contains:.2f}")
    return


@app.cell
def _(L):
    quiz = L.quiz(
        "What is the main reason to log parameters alongside metrics in MLflow?",
        [
            "To make training run faster",
            "So you can reproduce and compare which configuration produced each score",
            "Because MLflow refuses to log metrics without parameters",
        ],
        answer="So you can reproduce and compare which configuration produced each score",
        why="Metrics without parameters tell you a score happened, not how to reproduce it.",
    )
    quiz.ui
    return (quiz,)


@app.cell
def _(quiz):
    quiz.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Writing mlruns/ into the git repository",
                "Point tracking_uri at a temp directory in tests/lessons or an external tracking server in production.",
            ),
            (
                "Passing a raw Windows path to set_tracking_uri",
                "Use Path(tmp).as_uri() so MLflow parses the file:// URI cleanly on Windows.",
            ),
            (
                "Comparing prompt changes by eye",
                "Log a fixed evaluation set with deterministic scorers (exact_match, contains) as MLflow metrics.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("104.10")
    return


if __name__ == "__main__":
    app.run()
