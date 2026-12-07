"""Grader for 101.12. Each test is named test_<exercise> or test_<exercise>__<detail>."""

import pytest

from pyclass import data


def test_Product(ex):
    p = ex.Product("P001", "Harbor Mug", 14.99)
    assert p.product_id == "P001"
    assert p.name == "Harbor Mug"
    assert p.price == 14.99


def test_Product__invalid_price(ex):
    with pytest.raises(ValueError):
        ex.Product("P001", "Freebie", 0.0)
    with pytest.raises(ValueError):
        ex.Product("P002", "Negative", -5.0)
    with pytest.raises(ValueError):
        ex.Product("P003", "Invalid", float("nan"))


def test_LineItem(ex):
    p = ex.Product("P001", "Harbor Mug", 12.50)
    item = ex.LineItem(p, 3)
    assert item.total == 37.50


def test_LineItem__invalid_quantity(ex):
    p = ex.Product("P001", "Harbor Mug", 12.50)
    with pytest.raises(ValueError):
        ex.LineItem(p, 0)
    with pytest.raises(ValueError):
        ex.LineItem(p, -2)


def test_Order(ex):
    o = ex.Order("O100")
    assert o.total == 0.0
    o.add(ex.LineItem(ex.Product("P1", "Mug", 10.00), 2))
    o.add(ex.LineItem(ex.Product("P2", "Kettle", 29.99), 1))
    assert len(o.items) == 2
    assert o.total == 49.99
    assert not ex.Order("O101").items, "each order should get its own list of items"


def test_Order_from_rows(ex):
    orders_df = data.load("orders", size="tiny")
    items_df = data.load("order_items", size="tiny")
    first_order = orders_df.iloc[0].to_dict()
    oid = first_order["order_id"]
    matching_items = items_df[items_df["order_id"] == oid].to_dict(orient="records")

    order = ex.Order.from_rows(first_order, matching_items)
    assert order.order_id == oid
    assert len(order.items) == len(matching_items)
    expected = round(sum(round(r["unit_price"] * r["quantity"], 2) for r in matching_items), 2)
    assert order.total == pytest.approx(expected), (
        "add line totals before tax, discount, or shipping"
    )
    assert order.items[0].product.name == matching_items[0]["product_id"], (
        "use the product ID as its name when no name is present"
    )


def test_Order_from_rows__empty_subclass(ex):
    class SpecialOrder(ex.Order):
        pass

    order = SpecialOrder.from_rows({"order_id": "O100"}, [])
    assert isinstance(order, SpecialOrder), "use cls in the alternative constructor"
    assert order.items == [] and order.total == 0.0


def test_DiscountedOrder(ex):
    d = ex.DiscountedOrder("O200", discount_pct=0.10)
    d.add(ex.LineItem(ex.Product("P1", "Kettle", 50.00), 1))
    assert d.total == 45.00
    assert isinstance(d, ex.Order)
    free = ex.DiscountedOrder("O201", discount_pct=1.0)
    free.add(ex.LineItem(ex.Product("P1", "Kettle", 50.00), 1))
    assert free.total == 0.0, "a full discount should yield zero"


def test_DiscountedOrder__invalid_discount(ex):
    with pytest.raises(ValueError):
        ex.DiscountedOrder("O201", discount_pct=-0.05)
    with pytest.raises(ValueError):
        ex.DiscountedOrder("O202", discount_pct=1.5)
