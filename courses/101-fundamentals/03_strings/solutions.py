"""101.03 · Strings & f-strings — reference solutions."""


def clean_name(s: str) -> str:
    """Strip surrounding whitespace and return ``s`` in Title Case."""
    return " ".join(s.split()).title()


def email_domain(email: str) -> str:
    """Return the lower-cased domain part of an email address (after ``@``)."""
    return email.strip().split("@", 1)[1].lower()


def make_sku(category: str, n: int) -> str:
    """Build a Harbor Goods SKU like ``"HG-KIT-00042"``."""
    prefix = category.strip()[:3].upper()
    return f"HG-{prefix}-{n:05d}"


def initials(full_name: str) -> str:
    """Return uppercase initials separated by dots, e.g. ``"A.L."``."""
    parts = full_name.split()
    if not parts:
        return ""
    return ".".join(p[0].upper() for p in parts) + "."


def receipt_line(name: str, qty: int, price: float, width: int = 40) -> str:
    """Format a single receipt line padded to ``width`` characters."""
    left = f"{name} x{qty}"
    right = f"${qty * price:,.2f}"
    gap = max(1, width - len(left) - len(right))
    return f"{left}{' ' * gap}{right}"
