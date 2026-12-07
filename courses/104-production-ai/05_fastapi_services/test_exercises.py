"""Grader for 104.05 — FastAPI web services."""

import pytest
from fastapi.testclient import TestClient

from pyclass import data


@pytest.fixture
def client(ex):
    with TestClient(ex.app, raise_server_exceptions=False) as http:
        yield http


def test_app__known_order(client):
    orders = data.load("orders", size="tiny")
    row = orders.dropna(subset=["customer_id"]).iloc[0]
    response = client.get(f"/orders/{row['order_id']}")
    assert response.status_code == 200, "A known Harbor order should return HTTP 200"
    assert response.json() == {
        "order_id": row["order_id"],
        "customer_id": row["customer_id"],
        "store_id": row["store_id"],
        "status": row["status"],
        "order_total": float(row["order_total"]),
    }


def test_app__guest_order(client):
    orders = data.load("orders", size="tiny")
    order_id = orders.loc[orders["customer_id"].isna(), "order_id"].iloc[0]
    response = client.get(f"/orders/{order_id}")
    assert response.status_code == 200, "Guest orders are real orders too"
    assert response.json()["customer_id"] is None, "Encode a missing customer ID as JSON null"


def test_app__missing_order(client):
    response = client.get("/orders/not-an-order")
    assert response.status_code == 404
    assert response.json() == {"detail": "Order not found"}


def test_app__store_filter(client):
    stores = data.load("stores", size="tiny")
    columns = ["store_id", "store_name", "city", "state", "region"]
    region = stores["region"].iloc[0]
    expected = stores.loc[stores["region"] == region, columns].to_dict(orient="records")
    response = client.get("/stores", params={"region": f" {region.swapcase()} "})
    assert response.status_code == 200
    assert response.json() == expected, "Match the region after trimming and ignoring case"


def test_app__all_and_no_stores(client):
    response = client.get("/stores")
    assert response.status_code == 200
    assert len(response.json()) == len(data.load("stores", size="tiny"))
    response = client.get("/stores", params={"region": "nowhere"})
    assert response.status_code == 200
    assert response.json() == [], "An empty collection is not a 404"


def test_app__quote(client):
    response = client.post(
        "/quote",
        json={
            "items": [
                {"sku": "MUG", "quantity": 2, "unit_price": 4.25},
                {"sku": "LID", "quantity": 3, "unit_price": 1.2},
            ]
        },
    )
    assert response.status_code == 200
    assert response.json() == {"item_count": 5, "total": 12.1}, "Sum quantities as well as costs"


def test_app__empty_and_invalid_quote(client):
    empty = client.post("/quote", json={"items": []})
    assert empty.status_code == 200
    assert empty.json() == {"item_count": 0, "total": 0.0}
    invalid = client.post(
        "/quote", json={"items": [{"sku": "MUG", "quantity": 0, "unit_price": 4.25}]}
    )
    assert invalid.status_code == 422, "FastAPI should reject a non-positive quantity"
