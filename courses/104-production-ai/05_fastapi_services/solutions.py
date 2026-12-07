"""Reference solutions for lesson 104.05 — FastAPI web services."""

from decimal import Decimal

from fastapi import FastAPI, HTTPException
from pandas import isna
from pydantic import BaseModel, Field

from pyclass import data

app = FastAPI(title="Harbor Goods Orders API")


class QuoteItem(BaseModel):
    sku: str
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0)


class QuoteRequest(BaseModel):
    items: list[QuoteItem]


@app.get("/orders/{order_id}")
def get_order(order_id: str) -> dict:
    """Return order details from the tiny orders table, or 404 if missing."""
    orders = data.load("orders", size="tiny")
    match = orders[orders["order_id"] == order_id]
    if match.empty:
        raise HTTPException(status_code=404, detail="Order not found")
    row = match.iloc[0]
    return {
        "order_id": str(row["order_id"]),
        "customer_id": None if isna(row["customer_id"]) else str(row["customer_id"]),
        "store_id": str(row["store_id"]),
        "status": str(row["status"]),
        "order_total": float(row["order_total"]),
    }


@app.get("/stores")
def list_stores(region: str | None = None) -> list[dict]:
    """Return stores from the tiny stores table, optionally filtered by region."""
    stores = data.load("stores", size="tiny")
    if region is not None:
        stores = stores[stores["region"].str.lower() == region.strip().lower()]
    cols = ["store_id", "store_name", "city", "state", "region"]
    return stores[cols].to_dict(orient="records")


@app.post("/quote")
def create_quote(req: QuoteRequest) -> dict:
    """Compute total item count and rounded total price for a quote request."""
    item_count = sum(item.quantity for item in req.items)
    # Convert via text to avoid carrying binary floating-point error into the sum.
    total = sum((item.quantity * Decimal(str(item.unit_price)) for item in req.items), Decimal(0))
    return {"item_count": item_count, "total": float(round(total, 2))}
