"""Deterministic generator for the fictional Harbor Goods Co. retail dataset.

The design is vectorised NumPy. Every random draw comes from ``default_rng([seed, tag...])``,
so the same seed always produces identical tables (see D9/D13 in the plan journal).

Seasonality is built in on purpose so the analytics lessons have real signal:
- an upward trend (~11% per year);
- a weekday pattern (Saturday peak);
- monthly seasonality with a December peak;
- Black Friday / Cyber Monday spikes;
- promotion lifts;
- category seasonality (Outdoor in summer, Outerwear in winter).
"""

from __future__ import annotations

import zlib
from collections.abc import Iterator
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import words
from .schema import END, START, SizeSpec

DAYS = pd.date_range(START, END, freq="D")
N_DAYS = len(DAYS)
ONLINE_STORE_ID = "S000"
CHANNELS = np.array(["store", "web", "mobile_app"])


def rng_for(seed: int, *tags: str | int) -> np.random.Generator:
    """Stable child RNG: the same (seed, tags) always gives the same stream, on every platform."""
    key = [int(seed)] + [zlib.crc32(t.encode()) if isinstance(t, str) else int(t) for t in tags]
    return np.random.default_rng(key)


def ids(prefix: str, numbers: np.ndarray, width: int) -> np.ndarray:
    """Format integers as zero-padded string IDs, e.g. ids('O', [1, 2], 4) -> ['O0001', 'O0002']."""
    return np.array([f"{prefix}{int(v):0{width}d}" for v in numbers], dtype=object)


def black_fridays() -> list[pd.Timestamp]:
    out = []
    for year in range(DAYS[0].year, DAYS[-1].year + 1):
        nov1 = pd.Timestamp(year=year, month=11, day=1)
        first_thu = nov1 + pd.Timedelta(days=(3 - nov1.day_of_week) % 7)
        out.append(first_thu + pd.Timedelta(days=22))  # 4th Thursday + 1
    return out


# --------------------------------------------------------------------------- dimensions


def make_promotions() -> pd.DataFrame:
    rows = []
    for year in range(DAYS[0].year, DAYS[-1].year + 1):
        yy = year % 100
        bf = next(d for d in black_fridays() if d.year == year)
        windows = [
            ("NEWYEAR", "New Year Kickoff", 0.15, (1, 2), (1, 10), "all"),
            ("SPRING", "Spring Refresh", 0.10, (3, 20), (4, 5), "all"),
            ("SUMMER", "Summer Outdoor", 0.15, (6, 15), (7, 10), "all"),
            ("BTS", "Back to School", 0.10, (8, 10), (8, 31), "online"),
            ("BLACKFRI", "Black Friday Weekend", 0.25, bf, bf + pd.Timedelta(days=3), "all"),
            ("HOLIDAY", "Holiday Gifts", 0.12, (12, 5), (12, 20), "online"),
        ]
        for key, name, pct, start, end, channel in windows:
            s = start if isinstance(start, pd.Timestamp) else pd.Timestamp(year, *start)
            e = end if isinstance(end, pd.Timestamp) else pd.Timestamp(year, *end)
            rows.append((f"{key}{yy:02d}", f"{name} {year}", pct, s, e, channel))
    return pd.DataFrame(
        rows,
        columns=["promo_code", "promo_name", "discount_pct", "start_date", "end_date", "channel"],
    )


def make_stores(spec: SizeSpec, seed: int) -> pd.DataFrame:
    rng = rng_for(seed, "stores")
    n_physical = spec.stores - 1
    loc_idx = rng.choice(
        len(words.LOCATIONS), size=n_physical, replace=n_physical > len(words.LOCATIONS)
    )
    types = rng.choice(
        ["Flagship", "Mall", "Outlet", "Neighborhood"], size=n_physical, p=[0.1, 0.4, 0.2, 0.3]
    )
    sqft_range = {
        "Flagship": (40_000, 60_000),
        "Mall": (15_000, 30_000),
        "Outlet": (10_000, 20_000),
        "Neighborhood": (6_000, 12_000),
    }
    sqft = np.array([rng.integers(*sqft_range[t]) // 100 * 100 for t in types])
    # 70% opened before the data window; the rest open during it (comparable-store lessons).
    pre = rng.random(n_physical) < 0.7
    pre[0] = True  # at least one physical store is always open
    pre_days = rng.integers(0, (DAYS[0] - pd.Timestamp("2010-01-01")).days, size=n_physical)
    opened = np.where(
        pre,
        (pd.Timestamp("2010-01-01") + pd.to_timedelta(pre_days, unit="D")).to_numpy(),
        DAYS[rng.integers(30, N_DAYS - 180, size=n_physical)].to_numpy(),
    )
    seen: dict[str, int] = {}
    rows = [
        (
            ONLINE_STORE_ID,
            "Harbor Goods Online",
            "Online",
            "Boston",
            "MA",
            "Online",
            pd.Timestamp("2015-03-01"),
            0,
        )
    ]
    for i in range(n_physical):
        city, state, region = words.LOCATIONS[loc_idx[i]]
        seen[city] = seen.get(city, 0) + 1
        name = f"Harbor Goods {city}" + (f" #{seen[city]}" if seen[city] > 1 else "")
        rows.append(
            (
                f"S{i + 1:03d}",
                name,
                types[i],
                city,
                state,
                region,
                pd.Timestamp(opened[i]),
                int(sqft[i]),
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "store_id",
            "store_name",
            "store_type",
            "city",
            "state",
            "region",
            "opened_date",
            "square_feet",
        ],
    )


def make_products(spec: SizeSpec, seed: int) -> tuple[pd.DataFrame, np.ndarray]:
    rng = rng_for(seed, "products")
    entries = [
        (cat, sub, med, noun)
        for cat, subs in words.CATALOG.items()
        for sub, (med, nouns) in subs.items()
        for noun in nouns
    ]
    n = spec.products
    idx = rng.integers(len(entries), size=n)
    adj = rng.choice(words.ADJECTIVES, size=n)
    brand = rng.choice(words.BRANDS, size=n)
    med = np.array([entries[i][2] for i in idx])
    price = np.maximum(np.floor(med * rng.lognormal(0, 0.35, size=n)), 4) + 0.99
    cost = np.round(price * rng.uniform(0.35, 0.65, size=n), 2)
    pre = rng.random(n) < 0.8
    pre[: max(1, n // 10)] = True  # the most popular products exist from day one
    launch = np.where(
        pre,
        (
            pd.Timestamp("2018-01-01") + pd.to_timedelta(rng.integers(0, 1460, size=n), unit="D")
        ).to_numpy(),
        DAYS[rng.integers(0, N_DAYS - 60, size=n)].to_numpy(),
    )
    df = pd.DataFrame(
        {
            "product_id": [f"P{i + 1:05d}" for i in range(n)],
            "sku": [f"HG-{entries[j][0][:3].upper()}-{i + 1:05d}" for i, j in enumerate(idx)],
            "product_name": [
                f"{b} {a} {entries[j][3]}" for b, a, j in zip(brand, adj, idx, strict=True)
            ],
            "category": [entries[j][0] for j in idx],
            "subcategory": [entries[j][1] for j in idx],
            "brand": brand,
            "unit_cost": cost,
            "list_price": np.round(price, 2),
            "launch_date": pd.to_datetime(launch),
            "is_active": rng.random(n) < 0.92,
        }
    )
    # Zipf-like popularity: product 1 is the best seller.
    popularity = 1.0 / np.arange(1, n + 1) ** 0.8
    return df, popularity


# ------------------------------------------------------------------------------ context


@dataclass
class Context:
    spec: SizeSpec
    seed: int
    stores: pd.DataFrame
    products: pd.DataFrame
    promotions: pd.DataFrame
    popularity: np.ndarray
    day_weights: np.ndarray
    customer_weights: np.ndarray
    customer_state: np.ndarray
    first_order_day: np.ndarray
    order_count: np.ndarray
    monthly_region_sales: dict[tuple[str, str], float] = field(default_factory=dict)
    next_order: int = 1
    next_return: int = 1
    next_event: int = 1
    next_session: int = 1


def day_weights(promotions: pd.DataFrame) -> np.ndarray:
    t = np.arange(N_DAYS) / 365.25
    w = np.exp(0.11 * t)
    w *= np.array([0.90, 0.88, 0.92, 0.97, 1.08, 1.22, 1.03])[DAYS.day_of_week]
    w *= np.array([0.80, 0.85, 0.95, 1.00, 1.05, 1.05, 1.00, 1.02, 0.95, 1.00, 1.15, 1.45])[
        DAYS.month - 1
    ]
    for bf in black_fridays():
        w[bf == DAYS] *= 2.5
        w[bf + pd.Timedelta(days=3) == DAYS] *= 2.0
        w[(bf.replace(month=12, day=10) <= DAYS) & (bf.replace(month=12, day=23) >= DAYS)] *= 1.25
        w[bf.replace(month=12, day=25) == DAYS] *= 0.2
    for p in promotions.itertuples():
        w[(p.start_date <= DAYS) & (p.end_date >= DAYS)] *= 1.12
    return w / w.sum()


def category_month_multiplier(products: pd.DataFrame) -> np.ndarray:
    """Shape (12, n_products): seasonal demand multiplier per calendar month."""
    mult = np.ones((12, len(products)))
    outdoor = (products["category"] == "Outdoor").to_numpy()
    outerwear = (products["subcategory"] == "Outerwear").to_numpy()
    smallapp = (products["subcategory"] == "Small Appliances").to_numpy()
    summer = np.array([0.6, 0.6, 0.9, 1.2, 1.5, 1.7, 1.7, 1.4, 1.0, 0.8, 0.6, 0.6])
    winter = np.array([1.5, 1.3, 0.9, 0.7, 0.5, 0.4, 0.4, 0.6, 0.9, 1.3, 1.6, 1.7])
    gifting = np.array([0.8, 0.9, 0.9, 0.9, 1.0, 1.0, 0.9, 0.9, 1.0, 1.0, 1.4, 1.9])
    mult[:, outdoor] = summer[:, None]
    mult[:, outerwear] = winter[:, None]
    mult[:, smallapp] = gifting[:, None]
    return mult


def build_context(spec: SizeSpec, seed: int) -> Context:
    stores = make_stores(spec, seed)
    products, popularity = make_products(spec, seed)
    promotions = make_promotions()
    rng = rng_for(seed, "customers-weights")
    cw = rng.pareto(1.3, size=spec.customers) + 0.05
    loc_idx = rng.integers(len(words.LOCATIONS), size=spec.customers)
    customer_state = np.array([words.LOCATIONS[i][1] for i in loc_idx])
    return Context(
        spec=spec,
        seed=seed,
        stores=stores,
        products=products,
        promotions=promotions,
        popularity=popularity,
        day_weights=day_weights(promotions),
        customer_weights=cw / cw.sum(),
        customer_state=customer_state,
        first_order_day=np.full(spec.customers, np.iinfo(np.int32).max, dtype=np.int64),
        order_count=np.zeros(spec.customers, dtype=np.int64),
    )


# ------------------------------------------------------------------------------- orders

STORE_HOURS = np.array(
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 5, 7, 9, 9, 8, 7, 7, 8, 9, 8, 6, 3, 0, 0], float
)
WEB_HOURS = np.array(
    [2, 1, 1, 1, 1, 1, 2, 3, 4, 5, 6, 6, 7, 7, 6, 6, 6, 7, 8, 9, 10, 9, 7, 4], float
)


def _timestamps(rng: np.random.Generator, day_idx: np.ndarray, hours_w: np.ndarray) -> np.ndarray:
    hours = rng.choice(24, size=len(day_idx), p=hours_w / hours_w.sum())
    secs = hours * 3600 + rng.integers(0, 3600, size=len(day_idx))
    return DAYS[day_idx].to_numpy() + secs.astype("timedelta64[s]")


def _active_promo(ctx: Context) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Per day: promo row index (-1 = none), discount pct, online-only flag."""
    idx = np.full(N_DAYS, -1)
    for i, p in enumerate(ctx.promotions.itertuples()):
        mask = (p.start_date <= DAYS) & (p.end_date >= DAYS) & (idx == -1)
        idx[mask] = i
    pct = np.where(idx >= 0, ctx.promotions["discount_pct"].to_numpy()[idx], 0.0)
    online_only = np.where(idx >= 0, ctx.promotions["channel"].to_numpy()[idx] == "online", False)
    return idx, pct, online_only


def orders_chunk(ctx: Context, chunk_no: int, day_idx: np.ndarray) -> dict[str, pd.DataFrame]:
    rng = rng_for(ctx.seed, "orders", chunk_no)
    n = len(day_idx)
    frac = day_idx / N_DAYS

    # channel mix shifts online over time
    u = rng.random(n)
    web_p, app_p = 0.35 + 0.15 * frac, 0.10 + 0.10 * frac
    channel_i = np.where(u < web_p, 1, np.where(u < web_p + app_p, 2, 0))
    is_store = channel_i == 0

    # timestamps, then sort the chunk chronologically
    ts = np.where(
        is_store, _timestamps(rng, day_idx, STORE_HOURS), _timestamps(rng, day_idx, WEB_HOURS)
    )
    order = np.argsort(ts, kind="stable")
    day_idx, channel_i, is_store, ts = day_idx[order], channel_i[order], is_store[order], ts[order]

    # store: physical stores weighted by size; fall back if not yet open
    stores = ctx.stores
    phys = stores[stores["store_id"] != ONLINE_STORE_ID]
    phys_open_day = ((phys["opened_date"] - DAYS[0]).dt.days).to_numpy()
    sw = phys["square_feet"].to_numpy(float)
    pick = rng.choice(len(phys), size=n, p=sw / sw.sum())
    not_open = phys_open_day[pick] > day_idx
    always = np.flatnonzero(phys_open_day <= 0)
    pick[not_open] = rng.choice(always, size=int(not_open.sum()))
    store_id = np.where(is_store, phys["store_id"].to_numpy()[pick], ONLINE_STORE_ID)
    store_state = np.where(is_store, phys["state"].to_numpy()[pick], "")

    # customer (guests have no id)
    guest_p = np.where(is_store, 0.30, np.where(channel_i == 1, 0.06, 0.0))
    guest = rng.random(n) < guest_p
    cust_idx = rng.choice(ctx.spec.customers, size=n, p=ctx.customer_weights)
    cust_idx = np.where(guest, -1, cust_idx)
    known = cust_idx >= 0
    np.minimum.at(ctx.first_order_day, cust_idx[known], day_idx[known])
    np.add.at(ctx.order_count, cust_idx[known], 1)
    customer_id = np.where(known, ids("C", np.maximum(cust_idx + 1, 0), 7), None)

    # promotions
    promo_idx, promo_pct, promo_online = _active_promo(ctx)
    p_idx, p_pct, p_online = promo_idx[day_idx], promo_pct[day_idx], promo_online[day_idx]
    eligible = (p_idx >= 0) & ~(p_online & is_store)
    uses_promo = eligible & (rng.random(n) < np.where(is_store, 0.15, 0.30))
    promo_code = np.where(
        uses_promo, ctx.promotions["promo_code"].to_numpy()[np.maximum(p_idx, 0)], None
    )
    order_pct = np.where(uses_promo, p_pct, 0.0)

    payment = np.where(
        is_store,
        rng.choice(
            ["card", "cash", "gift_card", "mobile_wallet"], size=n, p=[0.62, 0.18, 0.05, 0.15]
        ),
        rng.choice(
            ["card", "paypal", "gift_card", "mobile_wallet"], size=n, p=[0.70, 0.18, 0.05, 0.07]
        ),
    )
    status = np.where(rng.random(n) < 0.025, "cancelled", "completed")
    item_count = np.minimum(1 + rng.poisson(0.9, size=n), 8)

    # ---- order lines
    line_order = np.repeat(np.arange(n), item_count)
    starts = np.cumsum(item_count) - item_count
    line_no = np.arange(len(line_order)) - np.repeat(starts, item_count) + 1
    line_day = day_idx[line_order]
    line_month = DAYS.month.to_numpy()[line_day] - 1
    prods = ctx.products
    mult = category_month_multiplier(prods)
    prod_idx = np.empty(len(line_order), dtype=np.int64)
    for m in range(12):
        mask = line_month == m
        if mask.any():
            w = ctx.popularity * mult[m]
            prod_idx[mask] = rng.choice(len(prods), size=int(mask.sum()), p=w / w.sum())
    launch_day = ((prods["launch_date"] - DAYS[0]).dt.days).to_numpy()
    too_early = launch_day[prod_idx] > line_day
    core = np.flatnonzero(launch_day <= 0)
    core_w = ctx.popularity[core] / ctx.popularity[core].sum()
    prod_idx[too_early] = rng.choice(core, size=int(too_early.sum()), p=core_w)

    qty = np.minimum(1 + rng.poisson(0.35, size=len(line_order)), 6)
    years = DAYS.year.to_numpy()[line_day] - DAYS[0].year
    base = prods["list_price"].to_numpy()[prod_idx] * 1.03**years
    unit_price = np.round(np.floor(base) + 0.99, 2)
    markdown = np.where(
        rng.random(len(line_order)) < 0.08,
        rng.choice([0.10, 0.20, 0.30], size=len(line_order)),
        0.0,
    )
    disc = np.maximum(order_pct[line_order], markdown)
    gross = np.round(qty * unit_price, 2)
    net_amount = np.round(qty * unit_price * (1 - disc), 2)

    subtotal = np.round(np.bincount(line_order, gross, minlength=n), 2)
    net_sales = np.round(np.bincount(line_order, net_amount, minlength=n), 2)
    discount_amount = np.round(subtotal - net_sales, 2)
    shipping = np.where(~is_store & (net_sales < 50), 5.99, 0.0)
    tax_state = np.where(
        is_store, store_state, np.where(known, ctx.customer_state[np.maximum(cust_idx, 0)], "MA")
    )
    rate = np.array([words.TAX_RATES.get(s, 0.06) for s in tax_state])
    tax = np.round(net_sales * rate, 2)
    total = np.round(net_sales + shipping + tax, 2)

    order_ids = ids("O", np.arange(n) + ctx.next_order, 9)
    ctx.next_order += n
    order_date = DAYS[day_idx]

    orders = pd.DataFrame(
        {
            "order_id": order_ids,
            "order_ts": pd.to_datetime(ts),
            "order_date": order_date,
            "customer_id": customer_id,
            "store_id": store_id,
            "channel": CHANNELS[channel_i],
            "payment_method": payment,
            "promo_code": promo_code,
            "status": status,
            "item_count": item_count,
            "subtotal": subtotal,
            "discount_amount": discount_amount,
            "net_sales": net_sales,
            "shipping_amount": shipping,
            "tax_amount": tax,
            "order_total": total,
        }
    )
    items = pd.DataFrame(
        {
            "order_id": order_ids[line_order],
            "line_no": line_no,
            "product_id": prods["product_id"].to_numpy()[prod_idx],
            "quantity": qty,
            "unit_price": unit_price,
            "discount_pct": disc,
            "net_amount": net_amount,
        }
    )

    # monthly sales by region (completed orders) for sales_targets
    region = np.where(is_store, phys["region"].to_numpy()[pick], "Online")
    done = status == "completed"
    month_key = order_date.to_period("M").astype(str).to_numpy()
    sums = pd.Series(net_sales[done]).groupby([month_key[done], region[done]]).sum()
    for key, val in sums.items():
        ctx.monthly_region_sales[key] = ctx.monthly_region_sales.get(key, 0.0) + float(val)

    # returns (completed orders only; reasons skew by category)
    cat = prods["category"].to_numpy()[prod_idx]
    ret_p = np.where(cat == "Apparel", 0.12, np.where(cat == "Electronics", 0.07, 0.05))
    is_ret = (rng.random(len(line_order)) < ret_p) & done[line_order]
    ret_date = DAYS[line_day] + pd.to_timedelta(rng.integers(3, 46, size=len(line_order)), unit="D")
    is_ret &= ret_date <= DAYS[-1]
    ri = np.flatnonzero(is_ret)
    rq = rng.integers(1, qty[ri] + 1)
    returns = pd.DataFrame(
        {
            "return_id": ids("R", np.arange(len(ri)) + ctx.next_return, 8),
            "order_id": order_ids[line_order[ri]],
            "line_no": line_no[ri],
            "product_id": items["product_id"].to_numpy()[ri],
            "return_date": ret_date[ri],
            "quantity": rq,
            "reason": rng.choice(words.RETURN_REASONS, size=len(ri)),
            "refund_amount": np.round(net_amount[ri] / qty[ri] * rq, 2),
        }
    )
    ctx.next_return += len(ri)
    return {"orders": orders, "order_items": items, "returns": returns.sort_values("return_id")}


# ---------------------------------------------------------------------------- web events

EVENT_TYPES = np.array(["page_view", "product_view", "add_to_cart", "checkout", "purchase"])


def web_events_chunk(ctx: Context, chunk_no: int, day_idx: np.ndarray) -> pd.DataFrame:
    rng = rng_for(ctx.seed, "web", chunk_no)
    s = len(day_idx)
    frac = day_idx / N_DAYS
    start = np.sort(_timestamps(rng, day_idx, WEB_HOURS))
    known = rng.random(s) < 0.55
    cust = rng.choice(ctx.spec.customers, size=s, p=ctx.customer_weights)
    mobile_p = 0.45 + 0.15 * frac
    u = rng.random(s)
    device = np.where(u < mobile_p, "mobile", np.where(u < mobile_p + 0.08, "tablet", "desktop"))
    referrer = rng.choice(
        ["direct", "search", "email", "social", "ads"], size=s, p=[0.3, 0.3, 0.15, 0.15, 0.1]
    )

    n_views = 1 + rng.poisson(2.0, size=s)
    cart = rng.random(s) < 0.28
    checkout = cart & (rng.random(s) < 0.55)
    purchase = checkout & (rng.random(s) < 0.70)
    k = 1 + n_views + cart + checkout + purchase
    sess = np.repeat(np.arange(s), k)
    j = np.arange(len(sess)) - np.repeat(np.cumsum(k) - k, k)
    nv = n_views[sess]
    type_i = np.where(j == 0, 0, np.where(j <= nv, 1, 1 + (j - nv)))
    etype = EVENT_TYPES[type_i]

    pop = ctx.popularity / ctx.popularity.sum()
    viewed = rng.choice(len(ctx.products), size=len(sess), p=pop)
    first_view = viewed[np.cumsum(k) - k + 1]  # product of each session's first product_view
    prod_idx = np.where(type_i == 1, viewed, np.where(type_i == 2, first_view[sess], -1))
    pids = ctx.products["product_id"].to_numpy()
    product_id = np.where(prod_idx >= 0, pids[np.maximum(prod_idx, 0)], None)
    cats = np.array([f"/category/{c.lower()}" for c in ctx.products["category"]], dtype=object)
    prod_pages = np.array([f"/product/{p}" for p in ctx.products["product_id"]], dtype=object)
    landing = np.where(referrer[sess] == "search", cats[viewed], "/")
    page = np.select(
        [type_i == 0, type_i == 1, type_i == 2, type_i == 3],
        [landing, prod_pages[np.maximum(prod_idx, 0)], "/cart", "/checkout"],
        "/checkout/confirmation",
    )
    gaps = np.where(j == 0, 0, rng.integers(5, 181, size=len(sess)))
    offset = np.cumsum(gaps) - np.repeat(np.cumsum(gaps)[np.cumsum(k) - k] - 0, k)
    event_ts = start[sess] + offset.astype("timedelta64[s]")
    late = rng.random(len(sess)) < 0.03
    lag = np.where(
        late, rng.integers(600, 6 * 3600, size=len(sess)), rng.integers(1, 31, size=len(sess))
    )
    ingested = event_ts + lag.astype("timedelta64[s]")

    sid = ids("W", np.arange(s) + ctx.next_session, 9)
    eid = ids("E", np.arange(len(sess)) + ctx.next_event, 10)
    ctx.next_session += s
    ctx.next_event += len(sess)
    cid = np.where(known, ids("C", cust + 1, 7), None)
    return pd.DataFrame(
        {
            "event_id": eid,
            "session_id": sid[sess],
            "event_ts": pd.to_datetime(event_ts),
            "ingested_ts": pd.to_datetime(ingested),
            "customer_id": cid[sess],
            "event_type": etype,
            "product_id": product_id,
            "page": page,
            "device": device[sess],
            "referrer": referrer[sess],
        }
    )


# ----------------------------------------------------------------------------- inventory


def inventory_chunk(ctx: Context, chunk_no: int, store_idx: np.ndarray) -> pd.DataFrame:
    rng = rng_for(ctx.seed, "inventory", chunk_no)
    days = DAYS[-ctx.spec.inventory_days :]
    stores = ctx.stores.iloc[store_idx]
    n_s, n_p, n_d = len(stores), len(ctx.products), len(days)
    scale = ctx.popularity / ctx.popularity.max()
    base = rng.poisson(15 + 60 * scale[None, :], size=(n_s, n_p))
    noise = rng.normal(0, 0.3, size=(n_d, n_s, n_p)) * base[None, :, :]
    on_hand = np.clip(np.round(base[None, :, :] + noise), 0, None).astype(np.int64)
    on_hand[rng.random(on_hand.shape) < 0.02] = 0  # stockouts
    reorder = np.round(base * 0.3).astype(np.int64)
    on_order = np.where(on_hand < reorder[None, :, :], base[None, :, :] * 2, 0)
    d, s_, p = np.meshgrid(np.arange(n_d), np.arange(n_s), np.arange(n_p), indexing="ij")
    return pd.DataFrame(
        {
            "snapshot_date": days[d.ravel()],
            "store_id": stores["store_id"].to_numpy()[s_.ravel()],
            "product_id": ctx.products["product_id"].to_numpy()[p.ravel()],
            "on_hand": on_hand.ravel(),
            "on_order": on_order.ravel().astype(np.int64),
            "reorder_point": np.broadcast_to(reorder[None], on_hand.shape).ravel(),
        }
    )


# ------------------------------------------------------------------- post-order dimensions


def make_customers(ctx: Context) -> pd.DataFrame:
    rng = rng_for(ctx.seed, "customers")
    n = ctx.spec.customers
    first = rng.choice(words.FIRST_NAMES, size=n)
    last = rng.choice(words.LAST_NAMES, size=n)
    domain = rng.choice(words.EMAIL_DOMAINS, size=n)
    email = [
        f"{fn}.{ln}{i + 1}@{d}".lower()
        for i, (fn, ln, d) in enumerate(zip(first, last, domain, strict=True))
    ]
    state_to = {s: (c, r) for c, s, r in words.LOCATIONS}
    city = [state_to[s][0] for s in ctx.customer_state]
    region = [state_to[s][1] for s in ctx.customer_state]
    has_order = ctx.first_order_day < N_DAYS
    lead = rng.integers(0, 400, size=n)
    signup_rel = np.where(
        has_order, ctx.first_order_day - lead, rng.integers(-1460, N_DAYS, size=n)
    )
    signup = DAYS[0] + pd.to_timedelta(signup_rel, unit="D")
    tiers = np.select(
        [ctx.order_count >= 10, ctx.order_count >= 5, ctx.order_count >= 2],
        ["Platinum", "Gold", "Silver"],
        "Bronze",
    )
    return pd.DataFrame(
        {
            "customer_id": [f"C{i + 1:07d}" for i in range(n)],
            "first_name": first,
            "last_name": last,
            "email": email,
            "city": city,
            "state": ctx.customer_state,
            "region": region,
            "birth_year": rng.integers(1950, 2007, size=n),
            "loyalty_tier": tiers,
            "marketing_opt_in": rng.random(n) < 0.6,
            "signup_date": signup,
        }
    )


def make_sales_targets(ctx: Context) -> pd.DataFrame:
    rng = rng_for(ctx.seed, "targets")
    months = pd.period_range(DAYS[0], DAYS[-1], freq="M").astype(str)
    regions = sorted(set(ctx.stores["region"]))
    rows = []
    for m in months:
        for r in regions:
            actual = ctx.monthly_region_sales.get((m, r), 0.0)
            target = round(actual * rng.uniform(0.93, 1.08), -2)
            rows.append((pd.Timestamp(m + "-01"), r, float(target)))
    return pd.DataFrame(rows, columns=["month", "region", "target_net_sales"])


# ---------------------------------------------------------------------------- orchestration


def _chunks_by_count(counts: np.ndarray, per_chunk: int) -> list[np.ndarray]:
    """Split day indices into consecutive groups holding roughly ``per_chunk`` items each."""
    cum = np.cumsum(counts)
    group = np.minimum(cum // max(per_chunk, 1), cum[-1] // max(per_chunk, 1))
    return [np.flatnonzero(group == g) for g in np.unique(group)]


def iter_tables(spec: SizeSpec, seed: int) -> Iterator[tuple[str, pd.DataFrame]]:
    """Yield ``(table_name, chunk)`` pairs. A table may arrive in several chunks (large sizes)."""
    ctx = build_context(spec, seed)
    yield "stores", ctx.stores
    yield "products", ctx.products
    yield "promotions", ctx.promotions

    rng = rng_for(seed, "daily-counts")
    order_counts = rng.multinomial(spec.orders, ctx.day_weights)
    for c, days in enumerate(_chunks_by_count(order_counts, spec.chunk_orders)):
        day_idx = np.repeat(days, order_counts[days])
        yield from orders_chunk(ctx, c, day_idx).items()

    session_counts = rng.multinomial(spec.sessions, ctx.day_weights)
    for c, days in enumerate(_chunks_by_count(session_counts, spec.chunk_sessions)):
        yield "web_events", web_events_chunk(ctx, c, np.repeat(days, session_counts[days]))

    per_chunk = max(1, 4_000_000 // max(1, spec.products * spec.inventory_days))
    for c, start in enumerate(range(0, spec.stores, per_chunk)):
        yield (
            "inventory_daily",
            inventory_chunk(ctx, c, np.arange(start, min(start + per_chunk, spec.stores))),
        )

    yield "customers", make_customers(ctx)
    yield "sales_targets", make_sales_targets(ctx)


def build_tables(spec: SizeSpec, seed: int) -> dict[str, pd.DataFrame]:
    """Materialise every table in memory (fine for tiny/small/medium)."""
    parts: dict[str, list[pd.DataFrame]] = {}
    for name, df in iter_tables(spec, seed):
        parts.setdefault(name, []).append(df)
    return {name: pd.concat(dfs, ignore_index=True) for name, dfs in parts.items()}
