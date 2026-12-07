"""Exercises for lesson 104.05 — FastAPI web services."""

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Harbor Goods Orders API")


class QuoteItem(BaseModel):
    sku: str
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0)


class QuoteRequest(BaseModel):
    items: list[QuoteItem]


@app.get("/orders/{order_id}")
def get_order(order_id: str) -> dict:
    """Return order details (`order_id`, `customer_id`, `store_id`, `status`, `order_total`)
    from `data.load('orders', size='tiny')`. Use None for a missing customer ID.
    Raise `HTTPException(status_code=404, detail='Order not found')` if not found.

    >>> from fastapi.testclient import TestClient
    >>> TestClient(app).get('/orders/O000000001').json()['order_id']
    'O000000001'
    """
    raise NotImplementedError


@app.get("/stores")
def list_stores(region: str | None = None) -> list[dict]:
    """Return stores from `data.load('stores', size='tiny')` as dicts
    (`store_id`, `store_name`, `city`, `state`, `region`).

    If `region` is provided, strip surrounding whitespace and match it case-insensitively.
    Return an empty list when there are no matches.

    >>> from fastapi.testclient import TestClient
    >>> TestClient(app).get('/stores', params={'region': 'nowhere'}).json()
    []
    """
    raise NotImplementedError


@app.post("/quote")
def create_quote(req: QuoteRequest) -> dict:
    """Compute the total price for `req.items`.

    Return `{'item_count': <sum of quantities>, 'total': <rounded to 2 decimals>}`.
    Use zero for both values for an empty quote. The input models already reject
    non-positive quantities and negative prices.

    >>> from fastapi.testclient import TestClient
    >>> TestClient(app).post('/quote', json={'items': []}).json()
    {'item_count': 0, 'total': 0.0}
    """
    raise NotImplementedError
