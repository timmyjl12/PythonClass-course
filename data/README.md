# The Harbor Goods Co. dataset

**Harbor Goods Co.** is a *fictional* home-and-outdoor retailer. It has physical stores in five US regions plus an online store (`S000`). Every lesson in the course uses this one dataset, so skills carry from one lesson to the next.

The data is **generated**, not real. The same seed always produces the same data, and no real people or companies appear.

```python
from pyclass import data

orders = data.load("orders")                       # tiny + clean (committed, instant)
messy  = data.load("customers", variant="raw")     # deliberately messy copy for cleaning practice
bigger = data.load("order_items", size="small")    # generated on first use (~2 s)
path   = data.path("orders", size="medium", fmt="parquet")   # a file path for DuckDB / Polars / Spark
```

From the terminal:

```
uv run course data generate --size small                 # csv + parquet + xlsx + sqlite
uv run course data generate --size large --format parquet
uv run course data describe orders                        # data dictionary
```

## Sizes

| Size | Orders | Customers | Products | Stores | Formats | Where |
|---|---:|---:|---:|---:|---|---|
| `tiny` | 400 | 150 | 40 | 5 | CSV/JSONL | committed in `data/tiny/`; graders use it |
| `small` | 8,000 | 2,000 | 200 | 12 | CSV, Parquet, Excel, SQLite | generated on demand |
| `medium` | 250,000 | 50,000 | 1,000 | 40 | CSV, Parquet | generated on demand (~25 s) |
| `large` | 4,000,000 | 500,000 | 5,000 | 120 | Parquet (partitioned) | generated on demand for Spark (~1 min, < 2 GB RAM) |

Each size has a `clean` variant and a `raw` variant. `large` is clean only. Data covers **2022-01-01 → 2025-12-31**.

## Tables

| Table | One row per… | Key | Links to |
|---|---|---|---|
| `stores` | store (`S000` = online) | `store_id` | — |
| `products` | product | `product_id` (also unique `sku`) | — |
| `customers` | registered customer | `customer_id` | — |
| `promotions` | promo code | `promo_code` | — |
| `orders` | order | `order_id` | customers, stores, promotions |
| `order_items` | order line | `order_id` + `line_no` | orders, products |
| `returns` | returned line | `return_id` | order_items (`order_id`, `line_no`) |
| `inventory_daily` | store × product × day (last few weeks only) | `snapshot_date` + `store_id` + `product_id` | stores, products |
| `web_events` | clickstream event (JSONL) | `event_id` | customers (nullable), products (nullable) |
| `sales_targets` | month × region | `month` + `region` | — |

Run `uv run course data describe` to see every column and its type.

## Business rules (always true in `clean`)

- `order_items.net_amount = round(quantity × unit_price × (1 − discount_pct), 2)`
- `orders.net_sales = Σ order_items.net_amount` and `subtotal − discount_amount = net_sales`
- `orders.order_total = net_sales + shipping_amount + tax_amount`
- Online orders under $50 pay $5.99 shipping. Store orders pay none.
- Guest orders have no `customer_id`: about 30% of store orders and about 6% of web orders.
- Returns only happen on completed orders, 3–45 days later. A return never exceeds the purchased quantity.
- Web sessions follow the funnel `page_view → product_view → add_to_cart → checkout → purchase`.
- `ingested_ts` is always after `event_ts`. About 3% of events arrive late, by 10 minutes to 6 hours, for the streaming lessons.

## Patterns built in on purpose

These patterns give the analysis lessons something real to find:

- Growth of about 11% per year. Online and mobile share rises every year.
- Weekly rhythm with a Saturday peak.
- December peak, plus Black Friday and Cyber Monday spikes.
- Promotion windows lift sales, and some promotions are online-only.
- Outdoor products peak in summer, Outerwear in winter, and Small Appliances before the holidays.
- Product popularity is long-tailed: a few best sellers and many slow movers.
- Apparel has the highest return rate.

## The `raw` variant: what is wrong with it

The raw extract has the problems real exports have. `MESS_MANIFEST.csv` lists exactly how many rows each problem affects.

| Table | Problem | Rate |
|---|---|---:|
| orders | exact duplicate rows | 1% |
| orders | `order_date` as `MM/DD/YYYY` or `DD-Mon-YYYY` | 5% |
| orders | `order_total` as text like `$1,234.50` | 3% |
| orders | `customer_id` missing | 2% |
| order_items | negative `quantity` | 0.5% |
| order_items | `unit_price` × 100 (missing decimal point) | 0.2% |
| order_items | unknown `product_id` | 0.3% |
| customers | email in UPPER CASE with spaces | 4% |
| customers | email missing | 3% |
| customers | spaces around `first_name` | 3% |
| customers | lower-case `state` | 2% |
| customers | same person registered twice | 1% |
| products | `category` with odd case or spaces | 4% |
| products | `unit_cost` missing | 2% |

## Reproducibility

`data/tiny/MANIFEST.sha256` holds the SHA-256 of every committed text file. CI regenerates `tiny` and fails if a single byte changes. If you change the generator on purpose, regenerate with `uv run course data generate --size tiny` and commit the new files together with the generator change.
