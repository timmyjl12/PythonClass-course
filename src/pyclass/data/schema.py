"""Table contracts and size presets for the Harbor Goods Co. retail dataset."""

from __future__ import annotations

from dataclasses import dataclass

START = "2022-01-01"
END = "2025-12-31"
DEFAULT_SEED = 42


@dataclass(frozen=True)
class SizeSpec:
    name: str
    stores: int
    products: int
    customers: int
    orders: int
    inventory_days: int
    sessions: int
    chunk_orders: int
    chunk_sessions: int
    text: bool  # write CSV/JSONL
    raw: bool  # also produce the messy "raw" variant
    formats: tuple[str, ...]  # formats written by default


SIZES: dict[str, SizeSpec] = {
    "tiny": SizeSpec("tiny", 5, 40, 150, 400, 14, 300, 400, 300, True, True, ("csv",)),
    "small": SizeSpec(
        "small",
        12,
        200,
        2_000,
        8_000,
        30,
        6_000,
        8_000,
        6_000,
        True,
        True,
        ("csv", "parquet", "xlsx", "sqlite"),
    ),
    "medium": SizeSpec(
        "medium",
        40,
        1_000,
        50_000,
        250_000,
        30,
        120_000,
        250_000,
        120_000,
        True,
        True,
        ("csv", "parquet"),
    ),
    "large": SizeSpec(
        "large",
        120,
        5_000,
        500_000,
        4_000_000,
        7,
        1_500_000,
        400_000,
        250_000,
        False,
        False,
        ("parquet",),
    ),
}

# Column kinds: str, int, float, bool, date, datetime
TABLES: dict[str, dict[str, str]] = {
    "stores": {
        "store_id": "str",
        "store_name": "str",
        "store_type": "str",
        "city": "str",
        "state": "str",
        "region": "str",
        "opened_date": "date",
        "square_feet": "int",
    },
    "products": {
        "product_id": "str",
        "sku": "str",
        "product_name": "str",
        "category": "str",
        "subcategory": "str",
        "brand": "str",
        "unit_cost": "float",
        "list_price": "float",
        "launch_date": "date",
        "is_active": "bool",
    },
    "customers": {
        "customer_id": "str",
        "first_name": "str",
        "last_name": "str",
        "email": "str",
        "city": "str",
        "state": "str",
        "region": "str",
        "birth_year": "int",
        "loyalty_tier": "str",
        "marketing_opt_in": "bool",
        "signup_date": "date",
    },
    "promotions": {
        "promo_code": "str",
        "promo_name": "str",
        "discount_pct": "float",
        "start_date": "date",
        "end_date": "date",
        "channel": "str",
    },
    "orders": {
        "order_id": "str",
        "order_ts": "datetime",
        "order_date": "date",
        "customer_id": "str",
        "store_id": "str",
        "channel": "str",
        "payment_method": "str",
        "promo_code": "str",
        "status": "str",
        "item_count": "int",
        "subtotal": "float",
        "discount_amount": "float",
        "net_sales": "float",
        "shipping_amount": "float",
        "tax_amount": "float",
        "order_total": "float",
    },
    "order_items": {
        "order_id": "str",
        "line_no": "int",
        "product_id": "str",
        "quantity": "int",
        "unit_price": "float",
        "discount_pct": "float",
        "net_amount": "float",
    },
    "returns": {
        "return_id": "str",
        "order_id": "str",
        "line_no": "int",
        "product_id": "str",
        "return_date": "date",
        "quantity": "int",
        "reason": "str",
        "refund_amount": "float",
    },
    "inventory_daily": {
        "snapshot_date": "date",
        "store_id": "str",
        "product_id": "str",
        "on_hand": "int",
        "on_order": "int",
        "reorder_point": "int",
    },
    "web_events": {
        "event_id": "str",
        "session_id": "str",
        "event_ts": "datetime",
        "ingested_ts": "datetime",
        "customer_id": "str",
        "event_type": "str",
        "product_id": "str",
        "page": "str",
        "device": "str",
        "referrer": "str",
    },
    "sales_targets": {
        "month": "date",
        "region": "str",
        "target_net_sales": "float",
    },
}

PRIMARY_KEYS: dict[str, tuple[str, ...]] = {
    "stores": ("store_id",),
    "products": ("product_id",),
    "customers": ("customer_id",),
    "promotions": ("promo_code",),
    "orders": ("order_id",),
    "order_items": ("order_id", "line_no"),
    "returns": ("return_id",),
    "inventory_daily": ("snapshot_date", "store_id", "product_id"),
    "web_events": ("event_id",),
    "sales_targets": ("month", "region"),
}

# (child table, child columns, parent table, parent columns). Nullable child values are skipped.
FOREIGN_KEYS: list[tuple[str, tuple[str, ...], str, tuple[str, ...]]] = [
    ("orders", ("customer_id",), "customers", ("customer_id",)),
    ("orders", ("store_id",), "stores", ("store_id",)),
    ("orders", ("promo_code",), "promotions", ("promo_code",)),
    ("order_items", ("order_id",), "orders", ("order_id",)),
    ("order_items", ("product_id",), "products", ("product_id",)),
    ("returns", ("order_id", "line_no"), "order_items", ("order_id", "line_no")),
    ("inventory_daily", ("store_id",), "stores", ("store_id",)),
    ("inventory_daily", ("product_id",), "products", ("product_id",)),
    ("web_events", ("customer_id",), "customers", ("customer_id",)),
    ("web_events", ("product_id",), "products", ("product_id",)),
]

JSONL_TABLES = {"web_events"}


def text_format(table: str) -> str:
    return "jsonl" if table in JSONL_TABLES else "csv"
