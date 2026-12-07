"""Grader for 101.04. Each test is named test_<exercise> or test_<exercise>__<detail>."""

from pyclass import data


def test_last_n_items(ex):
    assert ex.last_n_items(["a", "b", "c", "d"], 2) == ["c", "d"]
    assert ex.last_n_items(["a", "b", "c"], 3) == ["a", "b", "c"]


def test_last_n_items__zero(ex):
    assert ex.last_n_items(["a", "b"], 0) == [], (
        "n=0 should give an empty list (watch out: items[-0:] is everything)"
    )


def test_add_to_cart(ex):
    assert ex.add_to_cart(["mug"], "kettle") == ["mug", "kettle"]


def test_add_to_cart__does_not_mutate(ex):
    cart = ["mug"]
    ex.add_to_cart(cart, "kettle")
    assert cart == ["mug"], "the original cart must not change. Copy it first"


def test_unique_categories(ex):
    assert ex.unique_categories(["Home", "Kitchen", "Home"]) == ["Home", "Kitchen"]
    assert ex.unique_categories([]) == []


def test_unique_categories__real_data(ex):
    products = data.load("products")
    expected = sorted(set(products["category"].tolist()))
    assert ex.unique_categories(products["category"].tolist()) == expected


def test_shared_products(ex):
    assert ex.shared_products(["P1", "P2", "P2"], ["P2", "P3"]) == ["P2"]
    assert ex.shared_products(["P1"], ["P2"]) == []


def test_store_label(ex):
    assert ex.store_label(("S001", "Boston", "MA")) == "S001 – Boston, MA"
    assert ex.store_label(("S000", "Online", "--")) == "S000 – Online, --"
