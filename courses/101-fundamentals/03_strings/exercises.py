"""101.03 · Strings & f-strings — exercises.

Work in workspace/101.03/exercises.py (created by `uv run course start 101.03`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.03`.
"""


def clean_name(s: str) -> str:
    """Strip surrounding whitespace and convert ``s`` to Title Case.

    >>> clean_name("  harbor goods  ")
    'Harbor Goods'
    """
    raise NotImplementedError


def email_domain(email: str) -> str:
    """Return the lower-cased domain part of ``email`` (everything after ``@``).

    >>> email_domain("Alex@HarborGoods.EXAMPLE")
    'harborgoods.example'
    """
    raise NotImplementedError


def make_sku(category: str, n: int) -> str:
    """Build a Harbor Goods SKU like ``"HG-KIT-00042"``.

    Use the first 3 letters of ``category`` upper-cased, and ``n`` zero-padded
    to 5 digits.

    >>> make_sku("Kitchen", 42)
    'HG-KIT-00042'
    """
    raise NotImplementedError


def initials(full_name: str) -> str:
    """Return the upper-cased initials of each word in ``full_name``.

    >>> initials("Ada Lovelace")
    'AL'
    >>> initials("  grace   hopper  ")
    'GH'
    """
    raise NotImplementedError


def receipt_line(name: str, qty: int, price: float, width: int = 40) -> str:
    """Format a single receipt line padded to ``width`` characters.

    Left side: ``"{qty}x {name}"``. Right side: ``"${price:,.2f}"``.
    Pad with spaces in between so the total length is ``width`` (if the text
    already fits).

    >>> receipt_line("Camp Mug", 2, 24.5, width=30)
    '2x Camp Mug             $24.50'
    """
    raise NotImplementedError
