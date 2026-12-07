"""101.06 · Conditionals & match — exercises.

Work in workspace/101.06/exercises.py (created by `uv run course start 101.06`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.06`.
"""

from typing import Any


def shipping_fee(channel: str, net_sales: float) -> float:
    """Return the Harbor Goods shipping fee.

    - ``"store"`` orders always pay ``0.0``.
    - Online orders (any other channel) under ``50`` pay ``5.99``.
    - Otherwise ``0.0``.

    >>> shipping_fee("store", 12.0)
    0.0
    >>> shipping_fee("web", 49.99)
    5.99
    >>> shipping_fee("web", 50.0)
    0.0
    """
    raise NotImplementedError


def loyalty_tier(order_count: int) -> str:
    """Map a customer's order count to their Harbor Goods loyalty tier.

    - 10 or more: ``"Platinum"``
    - 5 to 9: ``"Gold"``
    - 2 to 4: ``"Silver"``
    - Fewer than 2: ``"Bronze"``

    >>> loyalty_tier(12)
    'Platinum'
    >>> loyalty_tier(5)
    'Gold'
    >>> loyalty_tier(1)
    'Bronze'
    """
    raise NotImplementedError


def describe_event(event: dict[str, Any]) -> str:
    """Describe an enriched web clickstream event dict using ``match`` / ``case``.

    Note: raw Harbor ``web_events`` rows carry ``product_id``; these inputs are
    enriched dicts that already include ``page``, ``sku``/``qty``, or ``amount``.

    Supported shapes:
    - ``{"event_type": "page_view", "page": page}`` -> ``"view:<page>"``
    - ``{"event_type": "add_to_cart", "sku": sku, "qty": qty}`` -> ``"cart:<sku>x<qty>"``
    - ``{"event_type": "purchase", "amount": amt}`` with ``amt >= 100`` -> ``"vip_purchase:<amt:.2f>"``
    - ``{"event_type": "purchase", "amount": amt}`` -> ``"purchase:<amt:.2f>"``
    - Anything else -> ``"unknown"``

    >>> describe_event({"event_type": "page_view", "page": "/home"})
    'view:/home'
    >>> describe_event({"event_type": "purchase", "amount": 120.5})
    'vip_purchase:120.50'
    """
    raise NotImplementedError


def is_valid_promo(code: str, today: str, promos: dict[str, dict[str, str]]) -> bool:
    """Return True if ``code`` exists in ``promos`` and ``today`` is within ``[start_date, end_date]``.

    Dates are ISO strings (``"YYYY-MM-DD"``).

    >>> promos = {"SAVE10": {"start_date": "2025-01-01", "end_date": "2025-01-31"}}
    >>> is_valid_promo("SAVE10", "2025-01-15", promos)
    True
    >>> is_valid_promo("SAVE10", "2025-02-01", promos)
    False
    """
    raise NotImplementedError
