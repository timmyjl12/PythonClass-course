"""Grader for 102.06 — PostgreSQL & SQLAlchemy Core (in-memory SQLite)."""

import pytest
from sqlalchemy import Table, create_engine, inspect, text


@pytest.fixture()
def engine():
    eng = create_engine("sqlite:///:memory:")
    yield eng
    eng.dispose()


def test_create_tables(ex, engine):
    tbl = ex.create_tables(engine)
    assert isinstance(tbl, Table), "return a SQLAlchemy Table"
    assert tbl.name == "products"
    insp = inspect(engine)
    assert "products" in insp.get_table_names(), "products table must be created on engine"
    cols = {c["name"] for c in insp.get_columns("products")}
    assert {"product_id", "product_name", "unit_price"} <= cols


def test_upsert_product(ex, engine):
    ex.create_tables(engine)
    with engine.begin() as conn:
        ex.upsert_product(
            conn, {"product_id": "P001", "product_name": "Camp Mug", "unit_price": 12.5}
        )
        ex.upsert_product(
            conn, {"product_id": "P001", "product_name": "Camp Mug v2", "unit_price": 14.0}
        )
        rows = conn.execute(
            text("SELECT product_id, product_name, unit_price FROM products")
        ).fetchall()
    assert rows == [("P001", "Camp Mug v2", 14.0)], "second upsert must update, not duplicate"


def test_bulk_insert(ex, engine):
    ex.create_tables(engine)
    batch = [
        {"product_id": "P001", "product_name": "Lantern", "unit_price": 29.99},
        {"product_id": "P002", "product_name": "Blanket", "unit_price": 45.00},
        {"product_id": "P003", "product_name": "Thermos", "unit_price": 22.50},
    ]
    with engine.begin() as conn:
        n = ex.bulk_insert(conn, batch)
        count = conn.execute(text("SELECT COUNT(*) FROM products")).scalar_one()
    assert n == 3
    assert count == 3


def test_bulk_insert__empty(ex, engine):
    ex.create_tables(engine)
    with engine.begin() as conn:
        assert ex.bulk_insert(conn, []) == 0


def test_get_connection_url__direct(ex):
    url = "postgresql+psycopg://harbor:secret@localhost:5432/harbor_goods"
    assert ex.get_connection_url({"PYCLASS_PG_URL": url}) == url


def test_get_connection_url__parts(ex):
    env = {
        "PGUSER": "harbor",
        "PGPASSWORD": "secret",
        "PGHOST": "db.local",
        "PGDATABASE": "harbor_goods",
    }
    assert ex.get_connection_url(env) == (
        "postgresql+psycopg://harbor:secret@db.local:5432/harbor_goods"
    )


def test_get_connection_url__missing_raises(ex):
    with pytest.raises((ValueError, KeyError)):
        ex.get_connection_url({})
