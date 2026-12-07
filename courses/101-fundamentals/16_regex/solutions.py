"""101.16 · Regular expressions — reference solutions."""

import re
from datetime import date, datetime

_SKU_RE = re.compile(r"^HG-[A-Z]{3}-\d{5}$")
_PROMO_RE = re.compile(r"\b([A-Z]{3,}\d{2})\b")
_ISO_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
_US_RE = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
_MON_RE = re.compile(r"^(\d{2})-([A-Za-z]{3})-(\d{4})$")
_EMAIL_RE = re.compile(r"\b([A-Za-z0-9._%+-])([A-Za-z0-9._%+-]*)(@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")


def is_valid_sku(s: str) -> bool:
    """Return ``True`` if ``s`` matches ``HG-ABC-12345``."""
    return bool(_SKU_RE.fullmatch(s))


def extract_promo_codes(text: str) -> list[str]:
    """Return all promo codes in ``text`` in order of appearance, without duplicates."""
    seen: set[str] = set()
    out: list[str] = []
    for code in _PROMO_RE.findall(text):
        if code not in seen:
            seen.add(code)
            out.append(code)
    return out


def normalise_phone(s: str) -> str | None:
    """Extract a 10-digit US phone number from ``s`` as ``"555-123-4567"``, or ``None``."""
    digits = re.sub(r"\D", "", s)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return None
    return f"{digits[:3]}-{digits[3:6]}-{digits[6:]}"


def parse_any_date(s: str) -> date | None:
    """Parse ``YYYY-MM-DD``, ``MM/DD/YYYY``, or ``DD-Mon-YYYY`` into a ``date``."""
    text = s.strip()
    if _ISO_RE.fullmatch(text):
        fmt = "%Y-%m-%d"
    elif _US_RE.fullmatch(text):
        fmt = "%m/%d/%Y"
    elif _MON_RE.fullmatch(text):
        fmt = "%d-%b-%Y"
    else:
        return None
    try:
        return datetime.strptime(text, fmt).date()
    except ValueError:
        return None


def mask_emails(text: str) -> str:
    """Replace each email address in ``text`` with ``<first_char>***@<domain>``."""
    return _EMAIL_RE.sub(r"\1***\3", text)
