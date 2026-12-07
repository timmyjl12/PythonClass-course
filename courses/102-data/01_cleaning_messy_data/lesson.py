import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd

    from pyclass import data
    from pyclass import lesson as L

    return L, data, mo, pd


@app.cell
def _(L):
    L.header("102.01")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Real data arrives messy

    Clean CSVs are rare. Real extracts have duplicate rows, mixed date formats, currency symbols in
    number columns, stray spaces, and broken foreign keys. In this lesson you will clean the
    **raw** variant of Harbor Goods and reconcile it against the **clean** variant.

    First, let's inspect `MESS_MANIFEST.csv`, which lists every problem injected into the raw data.
    """)
    return


@app.cell
def _(data, pd):
    manifest_path = data.folder("tiny", "raw") / "MESS_MANIFEST.csv"
    manifest = pd.read_csv(manifest_path)
    manifest
    return (manifest,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Load raw vs clean tables

    Pass `variant="raw"` to `data.load(...)` to get the messy extract. Notice how `order_date` and
    `order_total` come in as strings because of the mixed formats.
    """)
    return


@app.cell
def _(data):
    raw_orders = data.load("orders", variant="raw")
    clean_orders_ref = data.load("orders", variant="clean")
    raw_items = data.load("order_items", variant="raw")
    raw_customers = data.load("customers", variant="raw")
    raw_products = data.load("products", variant="raw")
    print("raw orders:", len(raw_orders), "| clean orders:", len(clean_orders_ref))
    print(raw_orders.dtypes[["order_id", "order_date", "order_total"]])
    return clean_orders_ref, raw_customers, raw_items, raw_orders, raw_products


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Exact duplicates

    Double-loaded extracts create exact duplicate rows. Check how many exist with
    `df.duplicated().sum()` and drop them with `df.drop_duplicates()`.
    """)
    return


@app.cell
def _(raw_orders):
    _dupes = raw_orders.duplicated().sum()
    deduped_orders = raw_orders.drop_duplicates(keep="first").reset_index(drop=True)
    print(f"Found {_dupes} exact duplicate rows -> {len(deduped_orders)} rows remain")
    return (deduped_orders,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Mixed date formats

    In `raw_orders`, most dates are ISO (`2024-03-15`), but 5% are `MM/DD/YYYY` or `DD-Mon-YYYY`.
    In pandas 2.x, `pd.to_datetime(s, format="mixed", errors="coerce")` parses all of them in one pass.
    When you know a column has only one format, pass an explicit `format=` instead so bad values fail fast.
    """)
    return


@app.cell
def _(deduped_orders, pd):
    _sample = deduped_orders.loc[
        ~deduped_orders["order_date"].astype(str).str.match(r"^\d{4}-\d{2}-\d{2}$"), "order_date"
    ].head(5)
    print("Sample non-ISO dates:", _sample.tolist())
    parsed_dates = pd.to_datetime(deduped_orders["order_date"], format="mixed", errors="coerce")
    print("Unparseable dates:", parsed_dates.isna().sum())
    return (parsed_dates,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Currency strings to numbers

    Some `order_total` values arrived formatted as text like `"$1,234.50"`. Strip `$` and `,`, then
    convert with `pd.to_numeric(..., errors="coerce")`.
    """)
    return


@app.cell
def _(deduped_orders, pd):
    _raw_str = deduped_orders["order_total"].astype("string")
    _bad = _raw_str[_raw_str.str.contains(r"\$", na=False)].head(5)
    print("Sample currency strings:", _bad.tolist())
    parsed_totals = pd.to_numeric(
        _raw_str.str.replace("$", "", regex=False).str.replace(",", "", regex=False).str.strip(),
        errors="coerce",
    ).astype(float)
    print(
        "Nulls after parsing:", parsed_totals.isna().sum(), "| sum:", round(parsed_totals.sum(), 2)
    )
    return (parsed_totals,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Text normalisation: emails, names, states & duplicate customers

    Text columns often hide whitespace and inconsistent casing:
    - **Emails**: `.str.strip().str.casefold()`
    - **Names**: `.str.strip()`
    - **State codes**: `.str.strip().str.upper()`

    Once emails are normalised, you can spot **duplicate customers** who registered twice under
    different `customer_id` values. For product categories, strip and casefold the labels to get
    consistent grouping keys. Missing emails and costs stay missing: case and whitespace are
    safe to fix, but guessing an address or price is not. A missing order `customer_id` might
    also be a legitimate guest checkout.
    """)
    return


@app.cell
def _(raw_customers, raw_products):
    _cust = raw_customers.copy()
    _cust["email_norm"] = _cust["email"].astype("string").str.strip().str.casefold()
    _cust["first_name"] = _cust["first_name"].astype("string").str.strip()
    _cust["state"] = _cust["state"].astype("string").str.strip().str.upper()
    _dupe_emails = _cust[_cust["email_norm"].notna() & _cust.duplicated("email_norm", keep=False)]
    print("Duplicate customer rows by normalised email:", len(_dupe_emails))
    _category_key = raw_products["category"].str.strip().str.casefold()
    print(
        "Distinct category labels before/after:",
        raw_products["category"].nunique(),
        _category_key.nunique(),
    )
    print("Missing emails:", _cust["email_norm"].isna().sum())
    print("Missing unit costs:", raw_products["unit_cost"].isna().sum())
    _dupe_emails[["customer_id", "first_name", "email", "email_norm", "state"]]
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · Negative quantities & IQR outliers

    In `order_items`, two numeric issues appear:
    1. **Negative quantities** (keying errors): decide whether to **flag** them for review or **fix**
       them (e.g. `abs()`), depending on business rules.
    2. **Price outliers** (`unit_price` × 100 from a missing decimal point): detect them with the
       **interquartile range (IQR)** rule — values outside `[Q1 - 1.5 * IQR, Q3 + 1.5 * IQR]`.
    """)
    return


@app.cell
def _(raw_items):
    _neg = raw_items[raw_items["quantity"] < 0]
    print("Negative quantity rows:", len(_neg))
    _prices = raw_items["unit_price"].astype(float)
    _q1, _q3 = _prices.quantile(0.25), _prices.quantile(0.75)
    _iqr = _q3 - _q1
    _outliers = raw_items[(_prices < _q1 - 1.5 * _iqr) | (_prices > _q3 + 1.5 * _iqr)]
    print(
        f"IQR bounds: [{_q1 - 1.5 * _iqr:.2f}, {_q3 + 1.5 * _iqr:.2f}] -> {len(_outliers)} outliers"
    )
    _outliers[["order_id", "line_no", "product_id", "quantity", "unit_price"]].head()
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 7 · Orphan keys with an anti-join

    An **orphan** is a child row whose foreign key does not exist in the parent table — here, an
    `order_items` row with a `product_id` missing from `products`. Find orphans with `~isin(...)`.
    """)
    return


@app.cell
def _(raw_items, raw_products):
    orphans = raw_items[~raw_items["product_id"].isin(raw_products["product_id"])]
    print("Orphan order_items rows:", len(orphans))
    orphans[["order_id", "line_no", "product_id", "quantity", "unit_price"]]
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 8 · Build `clean_orders()` and reconcile

    Put the steps into a single reusable function and **reconcile** the result against the clean
    reference table: compare row counts, match dates by `order_id`, and compare total `order_total`.
    Matching by ID catches swapped dates even when row counts and totals agree.
    """)
    return


@app.cell
def _(clean_orders_ref, pd, raw_orders):
    def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
        out = df.drop_duplicates(keep="first").reset_index(drop=True).copy()
        out["order_date"] = pd.to_datetime(out["order_date"], format="mixed", errors="coerce")
        out["order_total"] = pd.to_numeric(
            out["order_total"]
            .astype("string")
            .str.replace("$", "", regex=False)
            .str.replace(",", "", regex=False)
            .str.strip(),
            errors="coerce",
        ).astype(float)
        return out

    cleaned = clean_orders(raw_orders)
    print("Row count match:", len(cleaned) == len(clean_orders_ref))
    _dates = cleaned.set_index("order_id")["order_date"].sort_index()
    _ref_dates = clean_orders_ref.set_index("order_id")["order_date"].sort_index()
    print("Order dates match by order_id:", _dates.equals(_ref_dates))
    print("Missing dates after parsing:", _dates.isna().sum())
    print("Orders without a customer ID (left as missing):", cleaned["customer_id"].isna().sum())
    print(
        "Total order_total diff:",
        round(cleaned["order_total"].sum() - clean_orders_ref["order_total"].sum(), 4),
    )
    return


@app.cell
def _(manifest, mo):
    table_picker = mo.ui.dropdown(
        options=sorted(manifest["table"].unique().tolist()),
        value="orders",
        label="Inspect manifest by table:",
    )
    table_picker
    return (table_picker,)


@app.cell
def _(manifest, table_picker):
    manifest[manifest["table"] == table_picker.value][["mess_type", "rows_affected", "description"]]
    return


@app.cell
def _(L):
    q = L.quiz(
        "Why should you normalise emails BEFORE checking for duplicate customers?",
        [
            "Because pandas cannot deduplicate string columns",
            "Because ' ALICE@EX.COM ' and 'alice@ex.com' look different until stripped and casefolded",
            "Because casefolding removes missing values",
        ],
        answer="Because ' ALICE@EX.COM ' and 'alice@ex.com' look different until stripped and casefolded",
        why="Exact string comparison is case- and whitespace-sensitive; normalising first reveals hidden duplicates.",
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
                "Using `regex=True` when removing a literal dollar sign",
                "Modern pandas (2+) defaults to `regex=False`. With `regex=True`, bare `$` means end-of-string; use a pattern like `[$,]` to match dollar signs or commas.",
            ),
            (
                "Silently fixing negative quantities with `abs()` without checking",
                "A negative quantity might be a return rather than a typo. Flag first, confirm the business rule, then fix.",
            ),
            (
                "Dropping duplicates after mutating or without resetting the index",
                "Always `.reset_index(drop=True)` after `drop_duplicates()` so downstream `.loc` / positional indexing stays clean.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.01")
    return


if __name__ == "__main__":
    app.run()
