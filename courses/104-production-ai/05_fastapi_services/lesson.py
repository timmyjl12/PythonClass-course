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
    L.header("104.05")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## From a Flask page to a FastAPI service

    The old Flask lesson used `@app.route('/<name>')` to read a value from a URL. Its HTML form
    posted fields to `/postData` and redirected to a greeting. Keep the routing idea, but change
    the contract: a service returns JSON for other programs, not a page for a browser. This
    quote form sends product quantities instead of collecting an email or password.

    A **route** pairs an HTTP method with a URL path. In REST, URLs usually name resources
    such as stores or orders. `GET` reads them without changing them; `POST` submits data for
    processing. `POST /quote` calculates a price without saving an order.
    """)
    return


@app.cell
def _():
    from fastapi import FastAPI

    def build_status_api():
        api = FastAPI(title="Harbor status")

        @api.get("/status")
        def status():
            return {"status": "ready"}

        return api

    print("Routes:", list(build_status_api().openapi()["paths"]))
    return (FastAPI,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Read from the path and query string

    In `/orders/O000000001`, the ID fills the `{order_id}` slot in the path. In
    `/stores?region=Online`, `region` is a **query parameter**: it filters a collection rather
    than identifying one resource. Give it a default of `None` to make it optional.

    **Dependency injection** means FastAPI calls a helper you specify with `Depends` and
    passes its result to your route. Here the helper supplies the table. A test can substitute
    a tiny table without touching the handler. A missing order raises `HTTPException`; a
    filter that matches nothing returns an empty list and HTTP 200 (success).
    """)
    return


@app.cell
def _(FastAPI, data):
    from typing import Annotated

    from fastapi import Depends, HTTPException
    from fastapi.testclient import TestClient
    from pydantic import BaseModel

    class OrderSummary(BaseModel):
        order_id: str
        order_total: float

    def get_tables() -> dict:
        return {name: data.load(name, size="tiny") for name in ("orders", "stores")}

    def build_orders_api():
        api = FastAPI(title="Harbor orders")

        @api.get("/orders/{order_id}")
        def order(order_id: str, tables: Annotated[dict, Depends(get_tables)]) -> OrderSummary:
            orders = tables["orders"]
            matched = orders.loc[orders["order_id"] == order_id, "order_total"]
            if matched.empty:
                raise HTTPException(status_code=404, detail="Order not found")
            return OrderSummary(order_id=order_id, order_total=float(matched.iloc[0]))

        @api.get("/stores")
        def stores(
            tables: Annotated[dict, Depends(get_tables)], region: str | None = None
        ) -> list[str]:
            rows = tables["stores"]
            if region is not None:
                rows = rows[rows["region"].str.casefold() == region.casefold()]
            return rows["store_id"].tolist()

        return api

    with TestClient(build_orders_api()) as _client:
        print("Order:", _client.get("/orders/O000000001").json())
        _missing = _client.get("/orders/unknown")
        print("Missing:", _missing.status_code, _missing.json())
        print("Online stores:", _client.get("/stores", params={"region": "Online"}).json())
    return BaseModel, TestClient


@app.cell
def _(mo):
    mo.md(r"""
    ## Validate a JSON request and describe the response

    A Pydantic **model** describes the fields and rules for a payload. FastAPI validates
    incoming JSON before the handler runs. A quantity less than one returns HTTP 422
    (the request did not match the schema, or field rules). A typed response, such as
    `QuoteTotal`, also describes what a successful response contains.
    """)
    return


@app.cell
def _(BaseModel, FastAPI, TestClient):
    from pydantic import Field

    class QuoteLine(BaseModel):
        quantity: int = Field(gt=0)
        unit_cents: int = Field(ge=0)

    class QuoteTotal(BaseModel):
        total_cents: int

    def build_quote_api():
        api = FastAPI(title="Harbor quotes")

        @api.post("/quote")
        def quote(line: QuoteLine) -> QuoteTotal:
            return QuoteTotal(total_cents=line.quantity * line.unit_cents)

        return api

    with TestClient(build_quote_api()) as _client:
        _rejected = _client.post("/quote", json={"quantity": 0, "unit_cents": 425})
        print("Invalid quantity:", _rejected.status_code, _rejected.json()["detail"][0]["msg"])
    return (build_quote_api,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Try a quote, with no server

    `TestClient` sends an HTTP-shaped request directly to your app in the same process. No
    server starts and no network call is made. Check both the status code and the JSON body.
    Change the quantity below to post a new request.
    """)
    return


@app.cell
def _(mo):
    quantity = mo.ui.slider(1, 8, value=2, label="Mugs", show_value=True)
    quantity
    return (quantity,)


@app.cell
def _(TestClient, build_quote_api, quantity):
    with TestClient(build_quote_api()) as _client:
        _response = _client.post("/quote", json={"quantity": quantity.value, "unit_cents": 425})
        print("HTTP", _response.status_code, _response.json())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Read the API contract with OpenAPI

    **OpenAPI** is a machine-readable description of the routes, request bodies and responses.
    FastAPI generates it from the route definitions and models. On a running app it powers
    the interactive reference at `/docs`. Here you can inspect it directly without a server.
    """)
    return


@app.cell
def _(build_quote_api):
    _schema = build_quote_api().openapi()
    print("Quote request:", _schema["paths"]["/quote"]["post"]["requestBody"]["content"])
    print("Quantity rule:", _schema["components"]["schemas"]["QuoteLine"]["properties"]["quantity"])
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Returning a successful response with an error message",
                "Raise HTTPException with 404 when one order is missing.",
            ),
            (
                "Returning every column",
                "Return only contract fields. Do not expose unrelated customer data.",
            ),
            (
                "Starting a web server in the grader",
                "Use TestClient to exercise routes in process.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("104.05")
    return


if __name__ == "__main__":
    app.run()
