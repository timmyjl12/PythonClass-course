import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L
    from pyclass.spark import get_spark, why_unavailable

    return L, data, get_spark, mo, why_unavailable


@app.cell
def _(L):
    L.header("103.09")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Unity Catalog: one governance layer for data and AI

    When dozens of teams share a lakehouse, raw file paths like `s3://bucket/final_v2_REAL/` quickly turn
    into chaos. **Unity Catalog** gives every table, view, volume, and model a **three-level namespace**:

    ```
    catalog . schema . table
    harbor_prod . gold . daily_sales
    ```

    - **Catalog** — top-level boundary (often environment or business unit: `harbor_dev`, `harbor_prod`).
    - **Schema** (database) — logical group (such as `bronze`, `silver`, `gold`).
    - **Table / View / Volume** — the actual asset.
    """)
    return


@app.cell
def _(L, get_spark, mo, why_unavailable):
    spark = get_spark("lesson-103-09")
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    print("Current catalog:", spark.catalog.currentCatalog())
    print("Current database:", spark.catalog.currentDatabase())
    return (spark,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Local equivalent: Spark catalog databases and managed tables

    Locally, Spark uses a single default catalog (`spark_catalog`) with **databases** (schemas). Creating
    a database and saving a managed table mirrors how Unity Catalog organises `schema.table`.
    """)
    return


@app.cell
def _(L, data, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    spark.sql("CREATE DATABASE IF NOT EXISTS harbor_silver")
    _stores = spark.read.parquet(str(data.path("stores", size="small", fmt="parquet")))
    _stores.write.mode("overwrite").saveAsTable("harbor_silver.stores")
    _tables = spark.catalog.listTables("harbor_silver")
    print("Tables in harbor_silver:", [(t.name, t.tableType) for t in _tables])
    spark.sql(
        "SELECT region, COUNT(*) AS n_stores FROM harbor_silver.stores GROUP BY region"
    ).show()
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Managed tables vs External tables vs Volumes

    | Asset | Who manages storage? | When to use |
    |---|---|---|
    | **Managed table** | Unity Catalog (DROP deletes metadata **and** files) | Default for Bronze, Silver, and Gold tables |
    | **External table** | You own the cloud path (DROP removes metadata only) | Legacy data shared with external tools |
    | **Volume** (`/Volumes/<catalog>/<schema>/<volume>/...`) | Unity Catalog governs non-tabular files | Raw CSVs, JSONL drops, PDFs, ML artifacts |
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Least-privilege access with SQL `GRANT`

    Unity Catalog enforces permissions hierarchically. To query `harbor_prod.gold.daily_sales`, an analyst
    group needs `USE CATALOG`, `USE SCHEMA`, and `SELECT` on the table:

    ```sql
    GRANT USE CATALOG ON CATALOG harbor_prod TO `analysts`;
    GRANT USE SCHEMA  ON SCHEMA  harbor_prod.gold TO `analysts`;
    GRANT SELECT      ON TABLE   harbor_prod.gold.daily_sales TO `analysts`;
    ```

    And for raw file drops in a Volume:

    ```sql
    GRANT READ VOLUME ON VOLUME harbor_prod.bronze.raw_files TO `data_engineers`;
    ```

    Because every query runs through Unity Catalog, Databricks automatically records **column-level
    lineage** — showing which Bronze and Silver tables feed each Gold table and dashboard.
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "An analyst needs to query `harbor_prod.gold.daily_sales`. Which set of Unity Catalog grants is required?",
        [
            "Only GRANT SELECT ON TABLE harbor_prod.gold.daily_sales",
            "USE CATALOG on harbor_prod, USE SCHEMA on harbor_prod.gold, and SELECT on the table",
            "ALL PRIVILEGES on the entire metastore",
            "READ VOLUME on harbor_prod.gold",
        ],
        answer="USE CATALOG on harbor_prod, USE SCHEMA on harbor_prod.gold, and SELECT on the table",
        why="Unity Catalog requires USE CATALOG and USE SCHEMA along the path, plus SELECT on the table itself.",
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
                "Granting ALL PRIVILEGES to every user",
                "Follow least privilege: give analysts SELECT on Gold tables, and restrict Bronze/Silver writes to service principals.",
            ),
            (
                "Using external tables when managed tables would work",
                "Managed tables let Unity Catalog handle storage layout, predictive optimisation, and clean deletes automatically.",
            ),
            (
                "Reading raw files from raw cloud URLs instead of Volumes",
                "Use `/Volumes/<catalog>/<schema>/<volume>/...` so file access is audited and governed alongside tables.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("103.09")
    return


if __name__ == "__main__":
    app.run()
