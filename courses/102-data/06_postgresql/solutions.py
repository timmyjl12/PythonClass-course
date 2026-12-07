"""102.06 · PostgreSQL & SQLAlchemy Core — reference solutions."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from sqlalchemy import Column, Connection, Engine, Float, MetaData, String, Table, insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

_METADATA = MetaData()
PRODUCTS_TABLE = Table(
    "products",
    _METADATA,
    Column("product_id", String, primary_key=True),
    Column("product_name", String, nullable=False),
    Column("unit_price", Float, nullable=False),
)


def create_tables(engine: Engine) -> Table:
    """Create the products table on engine and return the SQLAlchemy Table."""
    _METADATA.create_all(engine)
    return PRODUCTS_TABLE


def upsert_product(conn: Connection, row: Mapping[str, Any]) -> None:
    """Insert a product or update product_name and unit_price on product_id conflict."""
    stmt = sqlite_insert(PRODUCTS_TABLE).values(**row)
    stmt = stmt.on_conflict_do_update(
        index_elements=["product_id"],
        set_={
            "product_name": stmt.excluded.product_name,
            "unit_price": stmt.excluded.unit_price,
        },
    )
    conn.execute(stmt)


def bulk_insert(conn: Connection, rows: Sequence[Mapping[str, Any]]) -> int:
    """Batch-insert rows into products and return the number of rows inserted."""
    batch = [dict(r) for r in rows]
    if not batch:
        return 0
    conn.execute(insert(PRODUCTS_TABLE), batch)
    return len(batch)


def get_connection_url(env: Mapping[str, str]) -> str:
    """Build a PostgreSQL SQLAlchemy connection URL from environment variables."""
    direct = env.get("PYCLASS_PG_URL", "").strip()
    if direct:
        return direct
    required = ("PGUSER", "PGPASSWORD", "PGHOST", "PGDATABASE")
    missing = [k for k in required if not env.get(k, "").strip()]
    if missing:
        raise ValueError(f"Missing required PostgreSQL env vars: {', '.join(missing)}")
    port = env.get("PGPORT", "5432").strip() or "5432"
    return (
        f"postgresql+psycopg://{env['PGUSER']}:{env['PGPASSWORD']}"
        f"@{env['PGHOST']}:{port}/{env['PGDATABASE']}"
    )
