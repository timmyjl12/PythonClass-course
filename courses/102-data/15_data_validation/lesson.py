import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    from typing import Literal

    import marimo as mo
    import pandas as pd
    import pandera.pandas as pa
    from pydantic import BaseModel, Field, ValidationError, field_validator

    from pyclass import data
    from pyclass import lesson as L

    return BaseModel, Field, L, Literal, ValidationError, data, field_validator, mo, pa, pd


@app.cell
def _(L):
    L.header("102.15")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why validate at boundaries?

    Bad data rarely crashes where it enters. A string `"$49.99"` or negative `order_total` slips silently
    into a pipeline and only blows up three notebooks later — or worse, quietly corrupts a revenue chart.

    **Validate at the boundary** (when JSON arrives from an API or a CSV lands from a vendor):

    - **Pydantic v2** validates **individual records** (API payloads, config dicts, event messages).
    - **Pandera** validates **whole DataFrames** (column types, value ranges, allowed categories, nulls).
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Pydantic v2 models

    Subclass `BaseModel` and declare typed fields. Use `Field(gt=0)` for numeric bounds, `Literal[...]` for
    allowed categories, and `@field_validator` for custom rules. Call `Model.model_validate(payload)` to
    parse and check a dict in one step.
    """)
    return


@app.cell
def _(BaseModel, Field, Literal, ValidationError, field_validator):
    class DemoOrder(BaseModel):
        order_id: str
        channel: Literal["store", "web", "mobile_app"]  # noqa: F821
        item_count: int = Field(gt=0)
        order_total: float = Field(gt=0)

        @field_validator("order_id")
        @classmethod
        def _not_blank(cls, v: str) -> str:
            cleaned = v.strip()
            if not cleaned:
                raise ValueError("order_id must not be blank")
            return cleaned

    _good = DemoOrder.model_validate(
        {"order_id": " O0001 ", "channel": "web", "item_count": "2", "order_total": "49.95"}
    )
    print("Valid:", _good)

    try:
        DemoOrder.model_validate(
            {"order_id": "", "channel": "fax", "item_count": 0, "order_total": -5}
        )
    except ValidationError as _exc:
        print(f"Caught {_exc.error_count()} validation errors:")
        for _err in _exc.errors():
            print(" -", _err["loc"], _err["msg"])
    return (DemoOrder,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Interactive record validator

    Try changing the channel or total below to see how Pydantic accepts or rejects the record.
    """)
    return


@app.cell
def _(mo):
    ch_input = mo.ui.dropdown(
        options=["web", "store", "mobile_app", "fax"], value="web", label="channel"
    )
    total_input = mo.ui.slider(-20, 200, value=45, label="order_total")
    mo.hstack([ch_input, total_input])
    return ch_input, total_input


@app.cell
def _(DemoOrder, ValidationError, ch_input, total_input):
    try:
        _rec = DemoOrder(
            order_id="O-LIVE", channel=ch_input.value, item_count=1, order_total=total_input.value
        )
        print("PASS:", _rec.model_dump())
    except ValidationError as _e:
        print("FAIL:", [(_err["loc"], _err["msg"]) for _err in _e.errors()])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Pandera DataFrame schemas on raw Harbor orders

    When you load a CSV table, validating row by row in Python is slow. **Pandera** checks entire pandas
    columns at once using a `DataFrameSchema`.

    Pass `lazy=True` to `schema.validate(df, lazy=True)` so Pandera collects **every** failure into
    `exc.failure_cases` instead of stopping on the first bad cell.
    """)
    return


@app.cell
def _(data, pa):
    _raw_orders = data.load("orders", variant="raw")
    _clean_orders = data.load("orders", variant="clean")

    demo_schema = pa.DataFrameSchema(
        {
            "order_id": pa.Column(str, nullable=False),
            "channel": pa.Column(
                str, pa.Check.isin(["store", "web", "mobile_app"]), nullable=False
            ),
            "status": pa.Column(str, pa.Check.isin(["completed", "cancelled"]), nullable=False),
            "net_sales": pa.Column(float, pa.Check.ge(0), nullable=False),
            "order_total": pa.Column(float, pa.Check.ge(0), nullable=False),
        },
        coerce=True,
    )

    demo_schema.validate(_clean_orders, lazy=True)
    print(f"Clean orders ({len(_clean_orders)} rows): PASSED")

    try:
        demo_schema.validate(_raw_orders, lazy=True)
        print("Raw orders: PASSED")
    except pa.errors.SchemaErrors as _err:
        _fc = _err.failure_cases
        print(f"Raw orders ({len(_raw_orders)} rows): FAILED with {len(_fc)} failure cases")
        print(_fc[["column", "check", "failure_case"]].head(8).to_string(index=False))
    return (demo_schema,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Data contracts between teams

    A **data contract** is a shared schema (Pydantic model or Pandera `DataFrameSchema`) checked in version
    control and run in CI:

    - **Producers** validate before publishing a table or API response.
    - **Consumers** validate immediately after loading, failing fast with a clear report instead of silent NaNs.
    - When a column changes (e.g. a new channel `"b2b"`), the schema diff makes the breaking change visible in PR review.
    """)
    return


@app.cell
def _(L):
    q_lazy = L.quiz(
        "Why pass `lazy=True` to `schema.validate(df, lazy=True)`?",
        [
            "It skips validation to run faster",
            "It collects all schema failures into one report instead of stopping at the first error",
            "It automatically deletes invalid rows from the DataFrame",
        ],
        answer="It collects all schema failures into one report instead of stopping at the first error",
        why="Lazy validation gathers every failing column and row into `exc.failure_cases` so you can fix all issues in one pass.",
    )
    q_lazy.ui
    return (q_lazy,)


@app.cell
def _(q_lazy):
    q_lazy.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Validating inside downstream charts instead of at the data boundary",
                "Validate once right after loading raw data so every downstream step can trust the types and ranges.",
            ),
            (
                "Forgetting `coerce=True` in Pandera when loading CSVs",
                "CSV columns often arrive as strings; `coerce=True` attempts safe type conversion and reports unparseable cells.",
            ),
            (
                "Silently dropping invalid rows without logging or counting them",
                "Always return or log `(valid, errors)` or `failure_cases` so data-quality regressions are visible.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.15")
    return


if __name__ == "__main__":
    app.run()
