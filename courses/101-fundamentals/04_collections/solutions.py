"""101.04 · Lists, tuples & sets — reference solutions."""


def last_n_items(items: list[str], n: int) -> list[str]:
    if n <= 0:
        return []  # items[-0:] would return the WHOLE list. That is a classic slicing trap.
    return items[-n:]


def add_to_cart(cart: list[str], item: str) -> list[str]:
    new_cart = cart.copy()
    new_cart.append(item)
    return new_cart


def unique_categories(categories: list[str]) -> list[str]:
    return sorted(set(categories))


def shared_products(basket_a: list[str], basket_b: list[str]) -> list[str]:
    return sorted(set(basket_a) & set(basket_b))


def store_label(store: tuple[str, str, str]) -> str:
    store_id, city, state = store
    return f"{store_id} – {city}, {state}"
