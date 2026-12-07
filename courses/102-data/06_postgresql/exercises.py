"""102.06 · PostgreSQL & SQLAlchemy Core — exercises.

Work in workspace/102.06/exercises.py, then run `uv run course check 102.06`.
All exercises run against an in-memory SQLite engine using SQLAlchemy 2 Core.
"""

from collections.abc import Mapping, Sequence
from typing import Any

from sqlalchemy import Connection, Engine, Table


def create_tables(engine: Engine) -> Table:
    """Create a ``products`` table on ``engine`` and return the SQLAlchemy ``Table``.

    Columns:
    - ``product_id`` (String, primary key)
    - ``product_name`` (String, not null)
    - ``unit_price`` (Float, not null)

    >>> from sqlalchemy import create_engine
    >>> tbl = create_tables(create_engine('sqlite:///:memory:'))
    >>> tbl.name
    'products'
    """
    raise NotImplementedError


def upsert_product(conn: Connection, row: Mapping[str, Any]) -> None:
    """Insert a product row or update ``product_name`` and ``unit_price`` if ``product_id`` exists.

    Expects the ``products`` table created by :func:`create_tables`.
    ``row`` has keys ``'product_id'``, ``'product_name'``, ``'unit_price'``.

    >>> # upsert_product(conn, {'product_id': 'P001', 'product_name': 'Mug', 'unit_price': 12.5})
    """
    raise NotImplementedError


def bulk_insert(conn: Connection, rows: Sequence[Mapping[str, Any]]) -> int:
    """Insert ``rows`` into the ``products`` table in one batch and return the number inserted.

    Returns ``0`` if ``rows`` is empty.

    >>> # bulk_insert(conn, [{'product_id': 'P001', 'product_name': 'Mug', 'unit_price': 12.5}])
    """
    raise NotImplementedError


def get_connection_url(env: Mapping[str, str]) -> str:
    """Build a PostgreSQL SQLAlchemy URL from ``env``.

    - If ``env.get('PYCLASS_PG_URL')`` is non-empty, return it directly.
    - Otherwise require ``PGUSER``, ``PGPASSWORD``, ``PGHOST``, and ``PGDATABASE``
      (optional ``PGPORT``, default ``'5432'``) and return
      ``'postgresql+psycopg://{PGUSER}:{PGPASSWORD}@{PGHOST}:{PGPORT}/{PGDATABASE}'``.
    - Raise ``ValueError`` (or ``KeyError``) if required variables are missing or empty.

    >>> get_connection_url({'PYCLASS_PG_URL': 'postgresql+psycopg://u:p@localhost:5432/db'})
    'postgresql+psycopg://u:p@localhost:5432/db'
    """
    raise NotImplementedError
