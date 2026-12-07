"""Exercises for 103.09 — Unity Catalog & data governance."""

from __future__ import annotations


def three_part_name(catalog: str, schema: str, table: str) -> str:
    """Build a normalised Unity Catalog three-part name ``catalog.schema.table``.

    Strip whitespace and lowercase each identifier. Every part must be non-empty
    and match ``^[a-z0-9_]+$``; otherwise raise ``ValueError``.

    >>> three_part_name(" Harbor_Prod ", "Gold", "Daily_Sales")
    'harbor_prod.gold.daily_sales'
    """
    raise NotImplementedError


def parse_three_part_name(full_name: str) -> tuple[str, str, str]:
    """Split a three-part name ``catalog.schema.table`` into ``(catalog, schema, table)``.

    Strip whitespace from each part. Raise ``ValueError`` if ``full_name`` does not have
    exactly three non-empty dot-separated parts.

    >>> parse_three_part_name("harbor_prod.gold.daily_sales")
    ('harbor_prod', 'gold', 'daily_sales')
    """
    raise NotImplementedError


def build_grant_sql(
    privilege: str, securable_type: str, securable_name: str, principal: str
) -> str:
    """Generate a Unity Catalog SQL ``GRANT`` statement.

    Format::

        GRANT <PRIVILEGE> ON <SECURABLE_TYPE> <securable_name> TO `<principal>`;

    Uppercase ``privilege`` and ``securable_type``; strip whitespace from all four
    arguments. Raise ``ValueError`` if any argument is empty after stripping.

    >>> build_grant_sql("select", "table", "harbor.gold.sales", "analysts")
    'GRANT SELECT ON TABLE harbor.gold.sales TO `analysts`;'
    """
    raise NotImplementedError


def volume_path(catalog: str, schema: str, volume: str, *parts: str) -> str:
    """Construct a Unity Catalog Volume POSIX path ``/Volumes/<catalog>/<schema>/<volume>/...``.

    Strip whitespace from ``catalog``, ``schema``, and ``volume`` (raise ``ValueError`` if
    any is empty). For each extra segment in ``parts``, strip leading/trailing ``/`` and
    append non-empty segments.

    >>> volume_path("harbor", "raw", "landing", "orders/", "2025.csv")
    '/Volumes/harbor/raw/landing/orders/2025.csv'
    """
    raise NotImplementedError
