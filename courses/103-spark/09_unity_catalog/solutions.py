"""Reference solutions for 103.09 — Unity Catalog & data governance."""

from __future__ import annotations

import re

_IDENT_RE = re.compile(r"^[a-z0-9_]+$")


def three_part_name(catalog: str, schema: str, table: str) -> str:
    cleaned = [p.strip().lower() for p in (catalog, schema, table)]
    for part in cleaned:
        if not _IDENT_RE.match(part):
            raise ValueError(f"Invalid Unity Catalog identifier: {part!r}")
    return ".".join(cleaned)


def parse_three_part_name(full_name: str) -> tuple[str, str, str]:
    parts = [p.strip() for p in full_name.split(".")]
    if len(parts) != 3 or any(not p for p in parts):
        raise ValueError(f"Expected 'catalog.schema.table', got {full_name!r}")
    return parts[0], parts[1], parts[2]


def build_grant_sql(
    privilege: str,
    securable_type: str,
    securable_name: str,
    principal: str,
) -> str:
    values = [v.strip() for v in (privilege, securable_type, securable_name, principal)]
    if any(not v for v in values):
        raise ValueError("All GRANT arguments must be non-empty strings")
    priv, sec_type, sec_name, princ = values
    return f"GRANT {priv.upper()} ON {sec_type.upper()} {sec_name} TO `{princ}`;"


def volume_path(catalog: str, schema: str, volume: str, *parts: str) -> str:
    base_parts = [p.strip() for p in (catalog, schema, volume)]
    if any(not p for p in base_parts):
        raise ValueError("catalog, schema, and volume must be non-empty")
    segments = ["/Volumes", *base_parts]
    for part in parts:
        cleaned = part.strip("/")
        if cleaned:
            segments.append(cleaned)
    return "/".join(segments)
