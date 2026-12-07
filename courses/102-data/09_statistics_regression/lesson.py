import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import pandas as pd
    import plotly.express as px
    from scipy import stats
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error, r2_score
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import PolynomialFeatures

    from pyclass import data
    from pyclass import lesson as L

    return (
        L,
        LinearRegression,
        PolynomialFeatures,
        data,
        mean_absolute_error,
        mo,
        np,
        pd,
        px,
        r2_score,
        stats,
        train_test_split,
    )


@app.cell
def _(L):
    L.header("102.09")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## From summaries to models

    Charts show *what* happened. Statistics and regression help you answer *how sure are we?* and
    *what should we expect for a new order?* In this lesson we cover:

    1. **Descriptive statistics** — summarizing a distribution with center and spread.
    2. **Correlation vs causation** — measuring linear relationships without over-claiming.
    3. **Hypothesis testing** — checking whether a difference between groups could be pure chance.
    4. **Linear regression** — predicting `order_total` from `item_count` and `channel` with
       `scikit-learn`, evaluating with train/test split, MAE, R², and residuals.
    5. **Overfitting** — why a complex model can look great on training data and fail on new data.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders", size="small")
    completed = orders[orders["status"] == "completed"].copy()
    completed[["order_id", "channel", "promo_code", "item_count", "order_total"]].head()
    return (completed,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Descriptive statistics & distributions

    When order totals are **right-skewed** (a few very large orders pull the average up), the **mean**
    is higher than the **median**. Always look at both, plus spread (**std** and quantiles).
    """)
    return


@app.cell
def _(completed):
    _s = completed["order_total"]
    print(
        f"count={_s.count():,}  mean=${_s.mean():.2f}  median=${_s.median():.2f}  "
        f"std=${_s.std():.2f}  p90=${_s.quantile(0.9):.2f}"
    )
    return


@app.cell
def _(completed, px):
    px.histogram(
        completed,
        x="order_total",
        nbins=40,
        title="Distribution of completed order totals",
        color_discrete_sequence=["#0072B2"],
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Correlation vs causation

    **Pearson correlation (`r`)** measures the strength and direction of a *linear* relationship
    between two numeric columns, from `-1` (perfect negative) to `+1` (perfect positive).

    Two variables can be strongly correlated without one causing the other (for example, ice cream
    sales and sunglasses sales both rise in summer because of weather).
    """)
    return


@app.cell
def _(completed):
    _cols = ["item_count", "subtotal", "discount_amount", "shipping_amount", "order_total"]
    completed[_cols].corr().round(3)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Hypothesis testing: do promo orders have a different AOV?

    Suppose promo orders have a different average order value (AOV) than non-promo orders. Could that
    difference just be random sampling noise? Two ways to check:

    - **Welch's t-test** (`scipy.stats.ttest_ind(..., equal_var=False)`): fast analytical test.
    - **Permutation test** (with NumPy): shuffle the group labels many times and see how often a
      difference this large happens by chance. The fraction of shuffles as extreme as the observed
      difference is the **p-value**.
    """)
    return


@app.cell
def _(completed, np, stats):
    _has_promo = completed["promo_code"].notna()
    _promo = completed.loc[_has_promo, "order_total"].to_numpy()
    _no_promo = completed.loc[~_has_promo, "order_total"].to_numpy()

    _t_stat, _p_ttest = stats.ttest_ind(_promo, _no_promo, equal_var=False)

    _obs_diff = abs(_promo.mean() - _no_promo.mean())
    _pooled = np.concatenate([_promo, _no_promo])
    _rng = np.random.default_rng(0)
    _n_promo = len(_promo)
    _extreme = sum(
        abs(_p[:_n_promo].mean() - _p[_n_promo:].mean()) >= _obs_diff
        for _p in (_rng.permutation(_pooled) for _ in range(500))
    )
    _p_perm = _extreme / 500

    print(f"Promo AOV:     ${_promo.mean():.2f} (n={len(_promo)})")
    print(f"Non-promo AOV: ${_no_promo.mean():.2f} (n={len(_no_promo)})")
    print(f"Welch t-test:  t={_t_stat:.2f}, p={_p_ttest:.4f}")
    print(f"Permutation:   p={_p_perm:.4f} (500 shuffles)")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Linear regression with `scikit-learn`

    Let us predict `order_total` from `item_count` and `channel`. Because `channel` is text
    (`store`, `web`, `mobile_app`), we turn it into numeric indicator columns with `pd.get_dummies`.

    We split the data into **80% train** (fit the model) and **20% test** (measure how well it
    generalizes to unseen orders). Two key metrics:

    - **MAE (Mean Absolute Error):** average dollar miss — easy to explain to stakeholders.
    - **R²:** share of variance explained (`1.0` = perfect, `0.0` = no better than predicting the mean).
    """)
    return


@app.cell
def _(LinearRegression, completed, mean_absolute_error, pd, r2_score, train_test_split):
    _X = pd.get_dummies(completed[["item_count", "channel"]], columns=["channel"], dtype=float)
    _y = completed["order_total"].astype(float)
    _X_train, _X_test, _y_train, _y_test = train_test_split(_X, _y, test_size=0.2, random_state=42)
    reg_model = LinearRegression().fit(_X_train, _y_train)
    _preds = reg_model.predict(_X_test)

    print(f"Test MAE: ${mean_absolute_error(_y_test, _preds):.2f}")
    print(f"Test R²:  {r2_score(_y_test, _preds):.3f}")
    for _col, _coef in zip(_X.columns, reg_model.coef_, strict=True):
        print(f"  coef[{_col}] = {_coef:+.2f}")
    print(f"  intercept = {reg_model.intercept_:+.2f}")

    residuals_df = pd.DataFrame(
        {"predicted": _preds, "actual": _y_test.to_numpy(), "residual": _y_test.to_numpy() - _preds}
    )
    return (residuals_df,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Residuals: checking where the model misses

    A **residual** is `actual - predicted`. Plotting residuals against predictions reveals whether
    errors are symmetric around zero or whether variance grows for larger orders.
    """)
    return


@app.cell
def _(px, residuals_df):
    _fig = px.scatter(
        residuals_df.sample(min(500, len(residuals_df)), random_state=0),
        x="predicted",
        y="residual",
        opacity=0.5,
        title="Residuals vs predicted order total",
        color_discrete_sequence=["#0072B2"],
    )
    _fig.add_hline(y=0, line_dash="dash", line_color="#D55E00")
    _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · Overfitting (interactive)

    A high-degree polynomial can wiggle through training points and drive **training error** down,
    while **test error** gets worse. Drag the polynomial degree slider to see when the model starts
    overfitting.
    """)
    return


@app.cell
def _(mo):
    degree_slider = mo.ui.slider(start=1, stop=9, step=1, value=1, label="Polynomial degree")
    degree_slider
    return (degree_slider,)


@app.cell
def _(LinearRegression, PolynomialFeatures, degree_slider, mean_absolute_error, np):
    _rng = np.random.default_rng(7)
    _x = np.linspace(0, 6, 40)
    _y = 2.0 * _x + 1.5 * np.sin(_x) + _rng.normal(0, 1.2, size=len(_x))
    _x_tr, _x_te = _x[:24].reshape(-1, 1), _x[24:].reshape(-1, 1)
    _y_tr, _y_te = _y[:24], _y[24:]

    _poly = PolynomialFeatures(degree=degree_slider.value)
    _m = LinearRegression().fit(_poly.fit_transform(_x_tr), _y_tr)
    _tr_mae = mean_absolute_error(_y_tr, _m.predict(_poly.transform(_x_tr)))
    _te_mae = mean_absolute_error(_y_te, _m.predict(_poly.transform(_x_te)))
    print(f"Degree {degree_slider.value}: train MAE = {_tr_mae:.2f}, test MAE = {_te_mae:.2f}")
    return


@app.cell
def _(L):
    q = L.quiz(
        "Your model has R² = 0.99 on the training set and R² = 0.31 on the test set. What is happening?",
        [
            "Overfitting — the model memorized noise in the training set",
            "Underfitting — the model is too simple",
            "Perfect generalization",
        ],
        answer="Overfitting — the model memorized noise in the training set",
        why="A large gap between training and test performance is the classic sign of overfitting.",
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
                "Evaluating a model on the same data it trained on",
                "always hold out a test set with `train_test_split`",
            ),
            (
                "Claiming causation from a high correlation",
                "correlation only measures co-movement; check for confounders",
            ),
            (
                "Reporting only the mean for skewed money columns",
                "report median and quantiles alongside the mean",
            ),
            (
                "Forgetting to seed random splits or permutation tests",
                "pass `random_state` / `seed` so results are reproducible",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.09")
    return


if __name__ == "__main__":
    app.run()
