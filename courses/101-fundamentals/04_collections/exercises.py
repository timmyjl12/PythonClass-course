"""101.04 · Lists, tuples & sets — exercises.

Work in workspace/101.04/exercises.py (created by `uv run course start 101.04`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.04`.
"""


def last_n_items(items: list[str], n: int) -> list[str]:
    """Return the last ``n`` items of ``items`` as a new list.

    >>> last_n_items(["a", "b", "c", "d"], 2)
    ['c', 'd']
    >>> last_n_items(["a", "b"], 0)
    []
    """
    raise NotImplementedError


def add_to_cart(cart: list[str], item: str) -> list[str]:
    """Return a NEW list with ``item`` added at the end. Do not change ``cart`` itself.

    >>> add_to_cart(["mug"], "kettle")
    ['mug', 'kettle']
    """
    raise NotImplementedError


def unique_categories(categories: list[str]) -> list[str]:
    """Return each category once, sorted A→Z.

    >>> unique_categories(["Home", "Kitchen", "Home"])
    ['Home', 'Kitchen']
    """
    raise NotImplementedError


def shared_products(basket_a: list[str], basket_b: list[str]) -> list[str]:
    """Return the products that appear in BOTH baskets, sorted A→Z, without duplicates.

    >>> shared_products(["P1", "P2", "P2"], ["P2", "P3"])
    ['P2']
    """
    raise NotImplementedError


def store_label(store: tuple[str, str, str]) -> str:
    """Turn a ``(store_id, city, state)`` tuple into a label like ``"S001 – Boston, MA"``.

    >>> store_label(("S001", "Boston", "MA"))
    'S001 – Boston, MA'
    """
    raise NotImplementedError
