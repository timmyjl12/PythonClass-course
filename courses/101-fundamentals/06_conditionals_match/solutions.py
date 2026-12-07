"""101.06 · Conditionals & match — reference solutions."""

from typing import Any


def shipping_fee(channel: str, net_sales: float) -> float:
    if channel == "store":
        return 0.0
    return 5.99 if net_sales < 50 else 0.0


def loyalty_tier(order_count: int) -> str:
    if order_count >= 10:
        return "Platinum"
    if order_count >= 5:
        return "Gold"
    if order_count >= 2:
        return "Silver"
    return "Bronze"


def describe_event(event: dict[str, Any]) -> str:
    match event:
        case {"event_type": "page_view", "page": page}:
            return f"view:{page}"
        case {"event_type": "add_to_cart", "sku": sku, "qty": qty}:
            return f"cart:{sku}x{qty}"
        case {"event_type": "purchase", "amount": amt} if amt >= 100:
            return f"vip_purchase:{amt:.2f}"
        case {"event_type": "purchase", "amount": amt}:
            return f"purchase:{amt:.2f}"
        case _:
            return "unknown"


def is_valid_promo(code: str, today: str, promos: dict[str, dict[str, str]]) -> bool:
    promo = promos.get(code)
    if promo is None:
        return False
    return promo["start_date"] <= today <= promo["end_date"]
