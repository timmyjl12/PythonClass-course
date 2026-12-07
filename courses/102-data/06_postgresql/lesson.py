import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import os

    import marimo as mo
    from sqlalchemy import (
        Column,
        Float,
        MetaData,
        String,
        Table,
        create_engine,
        insert,
        select,
        text,
    )
    from sqlalchemy.dialects.sqlite import insert as sqlite_insert

    from pyclass import data
    from pyclass import lesson as L

    return (
        Column,
        Float,
        L,
        MetaData,
        String,
        Table,
        create_engine,
        data,
        insert,
        mo,
        os,
        select,
        sqlite_insert,
        text,
    )


@app.cell
def _(L):
    L.header("102.06")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Client/server databases & PostgreSQL

    SQLite and DuckDB live inside your Python process. **PostgreSQL** is a **client/server**
    database: a separate server process handles concurrent writes, roles, transactions, and
    terabytes of data, while your Python code connects over TCP.

    To start a local Postgres container for practice (optional), choose your own temporary
    password. In PowerShell 7, `-MaskInput` keeps it out of your command history and off the screen:

    ```powershell
    $env:POSTGRES_PASSWORD = Read-Host -MaskInput "Choose a temporary Postgres password"
    docker run --rm -e POSTGRES_PASSWORD -e POSTGRES_DB=harbor_goods -p 127.0.0.1:5432:5432 postgres:16
    ```

    The loopback binding (`127.0.0.1`) makes the port available only on your machine.

    Everything in this lesson uses **SQLAlchemy 2 Core** against an always-available in-memory
    SQLite engine, plus an optional live PostgreSQL check at the end.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Connection URLs from environment variables

    **Never hard-code passwords in Python files.** Read `PYCLASS_PG_URL` (or `PGHOST`, `PGUSER`,
    `PGPASSWORD`, `PGDATABASE`) from `os.environ`. With **psycopg 3**, the SQLAlchemy URL looks
    like:

    `postgresql+psycopg://user:password@host:5432/database`
    """)
    return


@app.cell
def _(os):
    _url = os.environ.get("PYCLASS_PG_URL")
    print("PYCLASS_PG_URL set?", bool(_url))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · SQLAlchemy 2 Core: engines, tables & transactions

    An **Engine** manages a **connection pool** (reusing TCP connections instead of opening a new
    one per query). Use `with engine.begin() as conn:` for automatic commit on success and
    automatic **rollback** on error.
    """)
    return


@app.cell
def _(Column, Float, MetaData, String, Table, create_engine, data, insert, select):
    engine = create_engine("sqlite:///:memory:")
    metadata = MetaData()
    products_tbl = Table(
        "products",
        metadata,
        Column("product_id", String, primary_key=True),
        Column("product_name", String, nullable=False),
        Column("unit_price", Float, nullable=False),
    )
    metadata.create_all(engine)

    _sample = (
        data.load("products")[["product_id", "product_name", "list_price"]]
        .rename(columns={"list_price": "unit_price"})
        .head(5)
        .to_dict(orient="records")
    )
    with engine.begin() as _conn:
        _conn.execute(insert(products_tbl), _sample)

    with engine.connect() as _conn:
        _rows = _conn.execute(select(products_tbl).order_by(products_tbl.c.product_id)).fetchall()
    print(f"Inserted {len(_rows)} products via bulk executemany.")
    for _r in _rows[:3]:
        print(_r)
    return engine, products_tbl


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Upserts (`ON CONFLICT`) & bulk loading (`COPY`)

    An **upsert** inserts a row if the key is new, or updates it if the key already exists —
    making pipelines **idempotent** (safe to re-run). Both PostgreSQL and SQLite support
    `ON CONFLICT DO UPDATE`.

    For loading millions of rows into PostgreSQL, use PostgreSQL's native **`COPY ... FROM STDIN`**
    (via `psycopg` `cursor.copy(...)`), which is 10–50× faster than row-by-row `INSERT`.
    """)
    return


@app.cell
def _(engine, products_tbl, select, sqlite_insert):
    _updated = {"product_id": "P0001", "product_name": "Harbor Mug (Updated)", "unit_price": 19.99}
    _stmt = sqlite_insert(products_tbl).values(**_updated)
    _stmt = _stmt.on_conflict_do_update(
        index_elements=["product_id"],
        set_={
            "product_name": _stmt.excluded.product_name,
            "unit_price": _stmt.excluded.unit_price,
        },
    )
    with engine.begin() as _conn:
        _conn.execute(_stmt)
        _row = _conn.execute(
            select(products_tbl).where(products_tbl.c.product_id == "P0001")
        ).fetchone()
    print("After upsert:", _row)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · The repository pattern

    Keep SQL in one small **repository** class or module so the rest of your application calls
    plain Python methods (`repo.get_product("P0001")`) and can be unit-tested against in-memory
    SQLite.
    """)
    return


@app.cell
def _(engine, products_tbl, select):
    class ProductRepository:
        def __init__(self, eng):
            self._engine = eng

        def list_under(self, max_price: float) -> list[tuple]:
            with self._engine.connect() as conn:
                stmt = select(products_tbl).where(products_tbl.c.unit_price <= max_price)
                return list(conn.execute(stmt).fetchall())

    repo = ProductRepository(engine)
    print("Products <= $30:", len(repo.list_under(30.0)))
    return (repo,)


@app.cell
def _(mo):
    price_slider = mo.ui.slider(10, 200, value=50, step=10, label="Max unit price ($):")
    price_slider
    return (price_slider,)


@app.cell
def _(mo, price_slider, repo):
    _found = repo.list_under(float(price_slider.value))
    mo.md(f"Found **{len(_found)}** products at or below **${price_slider.value}**.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Optional live PostgreSQL check

    The course environment does not include a PostgreSQL driver. For this demo only, install
    it in the course environment from the repo root:

    ```powershell
    uv pip install "psycopg[binary]"
    ```

    Use `uv add` for dependencies in your own projects, not for this optional course demo.
    Set `PYCLASS_PG_URL` before opening the notebook. For the container above, use
    `postgresql+psycopg://postgres:<password>@127.0.0.1:5432/harbor_goods`, replacing
    `<password>` with your URL-encoded temporary password. Never paste the real URL into a notebook.

    The live `SELECT version()` check runs only interactively when the URL is set.
    Headless verification and the SQLite exercises do not require the driver or a server.
    """)
    return


@app.cell
def _(L, create_engine, os, text):
    from sqlalchemy.exc import ArgumentError, DBAPIError

    _reason = L.requires("postgres")
    if _reason:
        _pg_out = L.skipped(_reason)
    elif L.is_ci():
        _pg_out = L.skipped("The live PostgreSQL check is interactive only.")
    else:
        _pg_eng = None
        try:
            _pg_eng = create_engine(
                os.environ["PYCLASS_PG_URL"], connect_args={"connect_timeout": 3}
            )
            with _pg_eng.connect() as _c:
                _ver = _c.execute(text("SELECT version()")).scalar_one()
            _pg_out = f"Connected to: {_ver}"
        except ImportError:
            _pg_out = L.skipped(
                'Install the optional driver with `uv pip install "psycopg[binary]"`.'
            )
        except ArgumentError:
            _pg_out = L.skipped("Set PYCLASS_PG_URL to a valid postgresql+psycopg connection URL.")
        except DBAPIError:
            _pg_out = L.skipped(
                "Could not connect to PostgreSQL. Check that the server is running and the connection settings are correct."
            )
        finally:
            if _pg_eng is not None:
                _pg_eng.dispose()
    _pg_out
    return


@app.cell
def _(L):
    q = L.quiz(
        "What does `with engine.begin() as conn:` do if an exception is raised inside the block?",
        [
            "Commits all statements executed before the error",
            "Automatically rolls back the transaction so no partial writes persist",
            "Silently ignores the exception",
        ],
        answer="Automatically rolls back the transaction so no partial writes persist",
        why="`engine.begin()` wraps the block in a transaction: commit on normal exit, rollback on exception.",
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
                "Hard-coding database passwords in Python files",
                "Read `PYCLASS_PG_URL` (or `PG*` variables) from `os.environ` so secrets never enter Git.",
            ),
            (
                "Creating a new `create_engine(...)` inside every function call",
                "Create one engine per process so its connection pool can reuse connections.",
            ),
            (
                "Inserting 100,000 rows in a Python `for` loop with one commit per row",
                "Use `conn.execute(insert(tbl), rows)` for batches, or PostgreSQL `COPY` for very large loads.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.06")
    return


if __name__ == "__main__":
    app.run()
