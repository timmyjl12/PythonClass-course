"""Grader for 101.06. Each test is named test_<exercise> or test_<exercise>__<detail>."""


def test_shipping_fee(ex):
    assert ex.shipping_fee("web", 25.0) == 5.99
    assert ex.shipping_fee("mobile_app", 49.99) == 5.99
    assert ex.shipping_fee("web", 50.0) == 0.0
    assert ex.shipping_fee("mobile_app", 50.0) == 0.0
    assert ex.shipping_fee("web", 120.0) == 0.0


def test_shipping_fee__harbor_rows(ex):
    from pyclass import data

    orders = data.load("orders")
    for row in orders.head(25).itertuples(index=False):
        assert ex.shipping_fee(row.channel, float(row.net_sales)) == float(row.shipping_amount)


def test_shipping_fee__store_always_free(ex):
    assert ex.shipping_fee("store", 5.0) == 0.0, "store orders always have 0.0 shipping"
    assert ex.shipping_fee("store", 100.0) == 0.0


def test_loyalty_tier(ex):
    assert ex.loyalty_tier(0) == "Bronze"
    assert ex.loyalty_tier(1) == "Bronze"
    assert ex.loyalty_tier(2) == "Silver"
    assert ex.loyalty_tier(4) == "Silver"
    assert ex.loyalty_tier(5) == "Gold"
    assert ex.loyalty_tier(9) == "Gold"
    assert ex.loyalty_tier(10) == "Platinum"
    assert ex.loyalty_tier(25) == "Platinum"


def test_describe_event(ex):
    assert ex.describe_event({"event_type": "page_view", "page": "/sale"}) == "view:/sale"
    assert (
        ex.describe_event({"event_type": "add_to_cart", "sku": "HG-1", "qty": 2}) == "cart:HG-1x2"
    )
    assert ex.describe_event({"event_type": "purchase", "amount": 42.5}) == "purchase:42.50"


def test_describe_event__vip_threshold(ex):
    assert ex.describe_event({"event_type": "purchase", "amount": 99.99}) == "purchase:99.99"
    assert ex.describe_event({"event_type": "purchase", "amount": 100}) == "vip_purchase:100.00"
    assert ex.describe_event({"event_type": "purchase", "amount": 120.5}) == "vip_purchase:120.50"


def test_describe_event__unknown(ex):
    assert ex.describe_event({"event_type": "logout"}) == "unknown"
    assert ex.describe_event({"event_type": "add_to_cart", "sku": "HG-1"}) == "unknown"
    assert ex.describe_event({"event_type": "purchase"}) == "unknown"
    assert ex.describe_event({}) == "unknown"


def test_is_valid_promo(ex):
    promos = {"SPRING": {"start_date": "2025-03-01", "end_date": "2025-03-31"}}
    assert ex.is_valid_promo("SPRING", "2025-03-15", promos) is True
    assert ex.is_valid_promo("SPRING", "2025-03-01", promos) is True
    assert ex.is_valid_promo("SPRING", "2025-03-31", promos) is True


def test_is_valid_promo__invalid_or_expired(ex):
    promos = {"SPRING": {"start_date": "2025-03-01", "end_date": "2025-03-31"}}
    assert ex.is_valid_promo("SPRING", "2025-02-28", promos) is False
    assert ex.is_valid_promo("SPRING", "2025-04-01", promos) is False
    assert ex.is_valid_promo("NOPE", "2025-03-15", promos) is False
