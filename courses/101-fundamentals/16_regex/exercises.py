"""101.16 · Regular expressions — exercises.

Work in workspace/101.16/exercises.py (created by `uv run course start 101.16`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.16`.
"""

from datetime import date


def is_valid_sku(s: str) -> bool:
    """Return ``True`` if ``s`` is a valid Harbor Goods SKU: ``HG-XXX-12345``.

    Rules:
    - Starts with literal ``HG-``
    - Followed by exactly 3 uppercase ASCII letters (``A-Z``)
    - Followed by ``-`` and exactly 5 ASCII digits (``0-9``)
    - Nothing before or after.

    >>> is_valid_sku("HG-KIT-00001")
    True
    >>> is_valid_sku("hg-kit-00001")
    False
    """
    raise NotImplementedError


def extract_promo_codes(text: str) -> list[str]:
    """Return all Harbor Goods promo codes found in ``text``, in order of appearance.

    A promo code is an all-uppercase token of 3 to 12 letters immediately
    followed by 2 digits (e.g. ``SPRING22``, ``BLACKFRI22``, ``BTS22``),
    bounded by word boundaries.

    >>> extract_promo_codes("Use SPRING22 or BLACKFRI22 at checkout!")
    ['SPRING22', 'BLACKFRI22']
    """
    raise NotImplementedError


def normalise_phone(s: str) -> str | None:
    """Normalise a 10-digit US phone number to ``"XXX-XXX-XXXX"``, or return ``None``.

    Accepts optional leading ``+1`` or ``1`` country code, optional parentheses
    around the area code, and spaces, dots, or hyphens as separators.
    Returns ``None`` if the input does not represent a valid 10-digit US number.

    >>> normalise_phone("(555) 123-4567")
    '555-123-4567'
    >>> normalise_phone("555.123.4567")
    '555-123-4567'
    >>> normalise_phone("12345") is None
    True
    """
    raise NotImplementedError


def parse_any_date(s: str) -> date | None:
    """Parse a date string in ``YYYY-MM-DD``, ``MM/DD/YYYY``, or ``DD-Mon-YYYY`` format.

    Surrounding whitespace is ignored. Return ``None`` if ``s`` does not match
    any of the three formats or is not a valid calendar date.

    >>> parse_any_date("2024-03-15")
    datetime.date(2024, 3, 15)
    >>> parse_any_date("03/15/2024")
    datetime.date(2024, 3, 15)
    >>> parse_any_date("15-Mar-2024")
    datetime.date(2024, 3, 15)
    """
    raise NotImplementedError


def mask_emails(text: str) -> str:
    """Replace every email address in ``text`` with ``"[REDACTED]"``.

    >>> mask_emails("Contact ana@harborgoods.example for help.")
    'Contact [REDACTED] for help.'
    """
    raise NotImplementedError
