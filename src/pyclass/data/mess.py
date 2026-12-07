"""Turn clean tables into a realistic "raw" extract, the kind of messy data analysts get in practice.

Every mess type is injected into an exact, seeded number of rows (``max(1, round(rate * n))``).
Every mess type is also recorded in ``MESS_MANIFEST.csv``, so lessons and tests can check against it.
The raw variant is what 102.01 "Cleaning messy data" teaches against.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .synth import rng_for


@dataclass(frozen=True)
class MessRule:
    table: str
    name: str
    rate: float
    description: str


RULES: list[MessRule] = [
    MessRule(
        "orders", "duplicate_rows", 0.01, "Exact duplicate order rows (double-loaded extract)."
    ),
    MessRule(
        "orders",
        "mixed_date_formats",
        0.05,
        "order_date written as 'MM/DD/YYYY' or 'DD-Mon-YYYY' instead of ISO.",
    ),
    MessRule("orders", "currency_strings", 0.03, "order_total stored as text like '$1,234.50'."),
    MessRule("orders", "missing_customer", 0.02, "customer_id blanked on non-guest orders."),
    MessRule("order_items", "negative_quantity", 0.005, "quantity sign flipped (keying error)."),
    MessRule(
        "order_items",
        "price_outlier",
        0.002,
        "unit_price multiplied by 100 (missing decimal point).",
    ),
    MessRule("order_items", "orphan_product", 0.003, "product_id that does not exist in products."),
    MessRule(
        "customers", "email_case_whitespace", 0.04, "email upper-cased and padded with spaces."
    ),
    MessRule("customers", "missing_email", 0.03, "email is empty."),
    MessRule("customers", "name_whitespace", 0.03, "first_name has leading/trailing spaces."),
    MessRule("customers", "state_lowercase", 0.02, "state written in lower case."),
    MessRule(
        "customers",
        "duplicate_customer",
        0.01,
        "same person registered twice with a new customer_id.",
    ),
    MessRule(
        "products",
        "category_inconsistent",
        0.04,
        "category with stray case/whitespace, e.g. ' kitchen'.",
    ),
    MessRule("products", "missing_cost", 0.02, "unit_cost is empty."),
]


def _pick(
    rng: np.random.Generator, n: int, rate: float, eligible: np.ndarray | None = None
) -> np.ndarray:
    pool = np.arange(n) if eligible is None else np.flatnonzero(eligible)
    k = min(len(pool), max(1, round(rate * n)))
    return np.sort(rng.choice(pool, size=k, replace=False))


def make_raw(
    tables: dict[str, pd.DataFrame], seed: int
) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    """Return (raw tables, manifest). Tables without rules are passed through unchanged."""
    raw = {name: df.copy() for name, df in tables.items()}
    manifest: list[tuple[str, str, float, int, str]] = []

    def log(rule: MessRule, k: int) -> None:
        manifest.append((rule.table, rule.name, rule.rate, int(k), rule.description))

    rules = {(r.table, r.name): r for r in RULES}

    # ---- orders
    o = raw["orders"]
    rng = rng_for(seed, "mess", "orders")
    n = len(o)
    r = rules[("orders", "missing_customer")]
    idx = _pick(rng, n, r.rate, o["customer_id"].notna().to_numpy())
    o.loc[o.index[idx], "customer_id"] = None
    log(r, len(idx))

    o["order_date"] = o["order_date"].dt.strftime("%Y-%m-%d").astype(object)
    r = rules[("orders", "mixed_date_formats")]
    idx = _pick(rng, n, r.rate)
    dates = pd.to_datetime(o.loc[o.index[idx], "order_date"])
    alt = np.where(
        rng.random(len(idx)) < 0.5, dates.dt.strftime("%m/%d/%Y"), dates.dt.strftime("%d-%b-%Y")
    )
    o.loc[o.index[idx], "order_date"] = alt
    log(r, len(idx))

    o["order_total"] = o["order_total"].astype(object)
    r = rules[("orders", "currency_strings")]
    idx = _pick(rng, n, r.rate)
    o.loc[o.index[idx], "order_total"] = [f"${v:,.2f}" for v in o.loc[o.index[idx], "order_total"]]
    log(r, len(idx))

    r = rules[("orders", "duplicate_rows")]
    idx = _pick(rng, n, r.rate)
    o = (
        pd.concat([o, o.iloc[idx]])
        .sort_values(["order_ts", "order_id"], kind="stable")
        .reset_index(drop=True)
    )
    log(r, len(idx))
    raw["orders"] = o

    # ---- order_items
    it = raw["order_items"]
    rng = rng_for(seed, "mess", "order_items")
    n = len(it)
    used: set[int] = set()

    def fresh(rule: MessRule) -> np.ndarray:
        eligible = np.ones(n, bool)
        eligible[list(used)] = False
        picked = _pick(rng, n, rule.rate, eligible)
        used.update(picked.tolist())
        return picked

    r = rules[("order_items", "negative_quantity")]
    idx = fresh(r)
    it.loc[it.index[idx], "quantity"] *= -1
    log(r, len(idx))
    r = rules[("order_items", "price_outlier")]
    idx = fresh(r)
    it.loc[it.index[idx], "unit_price"] = (it.loc[it.index[idx], "unit_price"] * 100).round(2)
    log(r, len(idx))
    r = rules[("order_items", "orphan_product")]
    idx = fresh(r)
    it.loc[it.index[idx], "product_id"] = [f"P9{i:04d}" for i in range(len(idx))]
    log(r, len(idx))

    # ---- customers
    c = raw["customers"]
    rng = rng_for(seed, "mess", "customers")
    n = len(c)
    r = rules[("customers", "email_case_whitespace")]
    idx = _pick(rng, n, r.rate)
    c.loc[c.index[idx], "email"] = ["  " + e.upper() + " " for e in c.loc[c.index[idx], "email"]]
    log(r, len(idx))
    r = rules[("customers", "missing_email")]
    idx = _pick(rng, n, r.rate, ~np.isin(np.arange(n), idx))
    c.loc[c.index[idx], "email"] = None
    log(r, len(idx))
    r = rules[("customers", "name_whitespace")]
    idx = _pick(rng, n, r.rate)
    c.loc[c.index[idx], "first_name"] = [f" {v}  " for v in c.loc[c.index[idx], "first_name"]]
    log(r, len(idx))
    r = rules[("customers", "state_lowercase")]
    idx = _pick(rng, n, r.rate)
    c.loc[c.index[idx], "state"] = c.loc[c.index[idx], "state"].str.lower()
    log(r, len(idx))
    r = rules[("customers", "duplicate_customer")]
    idx = _pick(rng, n, r.rate)
    dup = c.iloc[idx].copy()
    dup["customer_id"] = [f"C9{i:06d}" for i in range(len(idx))]
    dup["signup_date"] = dup["signup_date"] + pd.Timedelta(days=30)
    c = pd.concat([c, dup], ignore_index=True)
    log(r, len(idx))
    raw["customers"] = c

    # ---- products
    p = raw["products"]
    rng = rng_for(seed, "mess", "products")
    n = len(p)
    r = rules[("products", "category_inconsistent")]
    idx = _pick(rng, n, r.rate)
    p.loc[p.index[idx], "category"] = [f" {v.lower()}" for v in p.loc[p.index[idx], "category"]]
    log(r, len(idx))
    r = rules[("products", "missing_cost")]
    idx = _pick(rng, n, r.rate)
    p.loc[p.index[idx], "unit_cost"] = np.nan
    log(r, len(idx))

    man = pd.DataFrame(
        manifest, columns=["table", "mess_type", "rate", "rows_affected", "description"]
    )
    return raw, man
