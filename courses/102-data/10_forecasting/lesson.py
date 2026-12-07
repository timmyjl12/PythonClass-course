import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import warnings

    import marimo as mo
    import numpy as np
    import pandas as pd
    import plotly.graph_objects as go
    from sklearn.ensemble import GradientBoostingRegressor
    from sklearn.metrics import mean_absolute_error
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    from statsmodels.tsa.statespace.sarimax import SARIMAX

    from pyclass import data
    from pyclass import lesson as L

    warnings.filterwarnings("ignore")
    return (
        ExponentialSmoothing,
        GradientBoostingRegressor,
        L,
        SARIMAX,
        data,
        go,
        mean_absolute_error,
        mo,
        np,
        pd,
    )


@app.cell
def _(L):
    L.header("102.10")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Forecasting Harbor Goods monthly sales

    Harbor Goods has four years of monthly sales (**2022–2025**) with ~11% annual growth and a strong
    December peak. Our goal is to forecast **2026** and know how much error to expect.

    We use `statsmodels` and `scikit-learn` (no Prophet). Every forecasting project follows the same
    discipline: split by time, beat a simple baseline, and backtest across multiple origins.
    """)
    return


@app.cell
def _(data):
    _orders = data.load("orders", size="small")
    _done = _orders[_orders["status"] == "completed"]
    monthly = _done.set_index("order_date")["net_sales"].resample("MS").sum().rename("net_sales")
    print(f"{len(monthly)} months: {monthly.index.min().date()} -> {monthly.index.max().date()}")
    monthly.tail(6)
    return (monthly,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Split by time (never shuffle)

    A random train/test split leaks the future into the past. Always hold out the **most recent** block
    of time as your test set — here, the last 12 months (2025).
    """)
    return


@app.cell
def _(monthly):
    train = monthly.iloc[:-12]
    test = monthly.iloc[-12:]
    print(f"Train: {len(train)} months ({train.index[0].date()} to {train.index[-1].date()})")
    print(f"Test:  {len(test)} months ({test.index[0].date()} to {test.index[-1].date()})")
    return test, train


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Baselines and error metrics

    Before fitting any complex model, build two baselines:
    - **Naive:** repeat the last observed value.
    - **Seasonal naive:** repeat the same month from last year.

    We measure accuracy with three metrics:
    - **MAE** (Mean Absolute Error): average dollar miss.
    - **MAPE** (Mean Absolute Percentage Error): average % miss on nonzero actuals. If all actuals are zero, it is undefined (`NaN`).
    - **sMAPE** (Symmetric MAPE): scales the error by the average magnitude of the actual and forecast. This demo omits pairs where both are zero, and reports `NaN` if none remain.
    """)
    return


@app.cell
def _(mean_absolute_error, np, pd, test, train):
    def eval_forecast(actual, pred, name):
        a = np.asarray(actual, dtype=float)
        p = np.asarray(pred, dtype=float)
        mae = float(mean_absolute_error(a, p))
        error = np.abs(a - p)
        nonzero_actuals = a != 0
        mape = (
            float(np.mean(error[nonzero_actuals] / np.abs(a[nonzero_actuals])) * 100)
            if nonzero_actuals.any()
            else float("nan")
        )
        scale = (np.abs(a) + np.abs(p)) / 2
        nonzero_pairs = scale != 0
        smape = (
            float(np.mean(error[nonzero_pairs] / scale[nonzero_pairs]) * 100)
            if nonzero_pairs.any()
            else float("nan")
        )
        return {
            "model": name,
            "MAE ($)": round(mae, 2),
            "MAPE (%)": round(mape, 2),
            "sMAPE (%)": round(smape, 2),
        }

    naive_pred = pd.Series(np.repeat(train.iloc[-1], len(test)), index=test.index)
    snaive_pred = pd.Series(train.iloc[-12:].to_numpy(), index=test.index)

    baseline_scores = [
        eval_forecast(test, naive_pred, "Naive"),
        eval_forecast(test, snaive_pred, "Seasonal Naive"),
    ]
    print("All-zero actuals and forecasts:", eval_forecast([0, 0], [0, 0], "Example"))
    pd.DataFrame(baseline_scores)
    return baseline_scores, eval_forecast, snaive_pred


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Classical models: Holt-Winters & SARIMAX

    **Holt-Winters** (`ExponentialSmoothing`) tracks level, trend, and seasonality directly. It is fast,
    interpretable, and hard to beat on clean monthly retail series.

    **SARIMAX** adds autoregressive and moving-average terms on top of seasonal differencing.
    """)
    return


@app.cell
def _(ExponentialSmoothing, SARIMAX, baseline_scores, eval_forecast, pd, test, train):
    hw_fit = ExponentialSmoothing(train, trend="add", seasonal="add", seasonal_periods=12).fit(
        optimized=True
    )
    hw_pred = hw_fit.forecast(len(test))

    sarimax_fit = SARIMAX(
        train,
        order=(1, 1, 0),
        seasonal_order=(1, 1, 0, 12),
        enforce_stationarity=False,
        enforce_invertibility=False,
    ).fit(disp=False)
    sarimax_pred = sarimax_fit.forecast(len(test))

    classical_scores = [
        *baseline_scores,
        eval_forecast(test, hw_pred, "Holt-Winters"),
        eval_forecast(test, sarimax_pred, "SARIMAX(1,1,0)(1,1,0,12)"),
    ]
    pd.DataFrame(classical_scores)
    return classical_scores, hw_pred, sarimax_pred


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Machine learning with lag features

    Tree models like `GradientBoostingRegressor` do not know about time natively, so we give them
    **lag features** (`lag_1`, `lag_2`, `lag_12`) and the calendar month. To forecast 12 steps ahead,
    we predict one month at a time and feed each prediction back as the next lag (**recursive forecasting**).
    """)
    return


@app.cell
def _(GradientBoostingRegressor, classical_scores, eval_forecast, monthly, pd, test, train):
    def build_lag_df(s):
        out = pd.DataFrame(
            {"y": s, "lag_1": s.shift(1), "lag_2": s.shift(2), "lag_12": s.shift(12)}
        )
        out["month"] = s.index.month
        return out.dropna()

    _train_df = build_lag_df(train)
    _feats = ["lag_1", "lag_2", "lag_12", "month"]
    _gbr = GradientBoostingRegressor(n_estimators=80, max_depth=3, random_state=42)
    _gbr.fit(_train_df[_feats], _train_df["y"])

    _hist = list(train.values)
    _preds = []
    for _dt in test.index:
        _row = pd.DataFrame(
            [{"lag_1": _hist[-1], "lag_2": _hist[-2], "lag_12": _hist[-12], "month": _dt.month}]
        )
        _yhat = float(_gbr.predict(_row)[0])
        _preds.append(_yhat)
        _hist.append(_yhat)

    gbr_pred = pd.Series(_preds, index=test.index)
    all_scores = [*classical_scores, eval_forecast(test, gbr_pred, "GradientBoosting (lags)")]
    pd.DataFrame(all_scores).sort_values("MAE ($)")
    return (gbr_pred,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Rolling-origin backtest

    One train/test split can be lucky or unlucky. A **rolling-origin backtest** evaluates the model
    across multiple cutoffs (e.g. forecasting 3 months ahead from several dates) to check stability.
    """)
    return


@app.cell
def _(ExponentialSmoothing, mean_absolute_error, monthly, np, pd):
    _rows = []
    for _cutoff in [24, 30, 36, 42]:
        _tr = monthly.iloc[:_cutoff]
        _te = monthly.iloc[_cutoff : _cutoff + 3]
        _fc = (
            ExponentialSmoothing(_tr, trend="add", seasonal="add", seasonal_periods=12)
            .fit(optimized=True)
            .forecast(len(_te))
        )
        _rows.append(
            {
                "origin": str(_tr.index[-1].date()),
                "horizon": len(_te),
                "MAE ($)": round(float(mean_absolute_error(_te, _fc)), 2),
            }
        )
    _bt = pd.DataFrame(_rows)
    print(f"Mean 3-month backtest MAE: ${np.mean(_bt['MAE ($)']):,.2f}")
    _bt
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · Interactive: compare models on 2025 and forecast 2026

    Pick a forecast model to compare against actual 2025 sales. In the 2026 chart, the shaded
    band is a heuristic: it scales the spread of training errors by a factor that grows with
    the forecast horizon. It is not a prediction interval and has no stated coverage.
    """)
    return


@app.cell
def _(mo):
    model_choice = mo.ui.dropdown(
        options=["Holt-Winters", "SARIMAX", "Seasonal Naive", "GradientBoosting"],
        value="Holt-Winters",
        label="2025 test model",
    )
    model_choice
    return (model_choice,)


@app.cell
def _(gbr_pred, go, hw_pred, model_choice, sarimax_pred, snaive_pred, test, train):
    _pred_map = {
        "Holt-Winters": hw_pred,
        "SARIMAX": sarimax_pred,
        "Seasonal Naive": snaive_pred,
        "GradientBoosting": gbr_pred,
    }
    _sel = _pred_map[model_choice.value]
    _fig = go.Figure()
    _fig.add_trace(
        go.Scatter(
            x=train.index, y=train.values, name="Train (2022–2024)", line={"color": "#666666"}
        )
    )
    _fig.add_trace(
        go.Scatter(
            x=test.index, y=test.values, name="Actual (2025)", line={"color": "#0072B2", "width": 3}
        )
    )
    _fig.add_trace(
        go.Scatter(
            x=_sel.index,
            y=_sel.values,
            name=model_choice.value,
            line={"color": "#D55E00", "dash": "dash", "width": 3},
        )
    )
    _fig.update_layout(
        title=f"2025 Holdout: Actual vs {model_choice.value}",
        yaxis_tickprefix="$",
        yaxis_tickformat=",.0f",
    )
    _fig
    return


@app.cell
def _(ExponentialSmoothing, go, monthly, np):
    _full_hw = ExponentialSmoothing(monthly, trend="add", seasonal="add", seasonal_periods=12).fit(
        optimized=True
    )
    _fc_2026 = _full_hw.forecast(12)
    _resid_std = float(np.std(_full_hw.resid, ddof=1))
    _steps = np.arange(1, 13)
    _half_width = 1.96 * _resid_std * np.sqrt(_steps / 6.0)
    _upper = _fc_2026 + _half_width
    _lower = np.maximum(_fc_2026 - _half_width, 0)

    _fig26 = go.Figure()
    _fig26.add_trace(
        go.Scatter(
            x=monthly.index, y=monthly.values, name="Actual (2022–2025)", line={"color": "#0072B2"}
        )
    )
    _fig26.add_trace(
        go.Scatter(
            x=_fc_2026.index,
            y=_fc_2026.values,
            name="2026 Forecast",
            line={"color": "#D55E00", "width": 3},
        )
    )
    _fig26.add_trace(
        go.Scatter(
            x=list(_fc_2026.index) + list(_fc_2026.index[::-1]),
            y=list(_upper) + list(_lower[::-1]),
            fill="toself",
            fillcolor="rgba(213,94,0,0.15)",
            line={"color": "rgba(255,255,255,0)"},
            name="Heuristic band (not calibrated)",
        )
    )
    _fig26.update_layout(
        title="Harbor Goods 2026 Monthly Sales Forecast",
        yaxis_tickprefix="$",
        yaxis_tickformat=",.0f",
    )
    _fig26
    return


@app.cell
def _(L):
    q = L.quiz(
        "Why must you split time-series data chronologically instead of randomly?",
        [
            "Random splits let future observations leak into the training set, making accuracy look artificially high",
            "scikit-learn does not allow random splits on pandas Series",
            "Chronological splits are faster to compute",
        ],
        answer="Random splits let future observations leak into the training set, making accuracy look artificially high",
        why="In production you only have past data when forecasting the future; your evaluation must mirror that.",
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
                "Using random train_test_split on time series",
                "always slice chronologically: `train = s.iloc[:-h]`, `test = s.iloc[-h:]`",
            ),
            (
                "Skipping baselines",
                "always beat naive and seasonal naive before trusting a complex model",
            ),
            ("Computing MAPE when actuals contain zeros", "filter out zeros or use sMAPE / MAE"),
            (
                "Reporting point forecasts without uncertainty",
                "distinguish an illustrative band from a prediction interval with validated coverage",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.10")
    return


if __name__ == "__main__":
    app.run()
