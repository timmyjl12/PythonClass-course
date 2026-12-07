"""Exercises for lesson 104.11 — Capstone: Harbor Insights API.

Replace each ``raise NotImplementedError`` and register the ``/health`` and
``/insights`` endpoints on ``app``. Load tiny Harbor data via ``pyclass.data``.
Set ``app.state.llm_client`` to an offline provider by default; read it at
request time so tests can inject a fake with ``name`` and ``chat(messages)``.

``GET /health`` returns ``health()``. ``GET /insights`` accepts optional
``region`` and ``month`` query parameters. A supplied month that does not
match YYYY-MM (01–12) returns 422. If no completed orders match, return 404
with ``{"detail": "No completed orders match the filter."}`` without calling
the provider. Otherwise return exactly
``{"kpis": compute_kpis(...), "summary": result.content, "model": client.name}``,
where ``result`` comes from sending ``build_prompt(kpis)`` as a user message.

Run ``uv run course check 104.11`` to grade your work.
"""

from __future__ import annotations

from typing import Any

import pandas as pd
from fastapi import FastAPI

app = FastAPI(title="Harbor Insights API")


def compute_kpis(
    orders: pd.DataFrame,
    stores: pd.DataFrame,
    region: str | None = None,
    month: str | None = None,
) -> dict[str, Any]:
    """Compute completed-order KPIs, optionally filtered by region and YYYY-MM month.

    Left join completed ``orders`` to ``stores`` on ``store_id``. Filter by
    ``region`` (case-insensitive) and by the YYYY-MM of ``order_date`` if
    these filters are provided. Return a dict with keys:
    - ``region``: the region filter as supplied, or ``"all"`` if omitted
    - ``month``: the month filter or ``"all"`` if omitted
    - ``orders``: int count of matching completed orders
    - ``net_sales``: float sum of ``net_sales``, rounded to 2 decimals
    - ``avg_order``: float mean of ``net_sales``, rounded to 2 decimals (0.0 if 0 orders)

    >>> import pandas as pd
    >>> o = pd.DataFrame({
    ...     "order_id": ["O1"], "store_id": ["S1"], "status": ["completed"],
    ...     "order_date": pd.to_datetime(["2024-03-10"]), "net_sales": [100.0],
    ... })
    >>> s = pd.DataFrame({"store_id": ["S1"], "region": ["Northeast"]})
    >>> compute_kpis(o, s, region="Northeast", month="2024-03")["net_sales"]
    100.0
    """
    raise NotImplementedError


def build_prompt(kpis: dict[str, Any]) -> str:
    """Turn a KPI dictionary into a grounded 2-sentence summary prompt.

    Use ``Summarise`` (case-insensitive) and ask for two sentences using
    only the supplied facts. Put the KPIs on the final line as a JSON object
    with the same keys, formatting the two money fields as two-decimal strings.
    A deterministic offline mock can then read labels rather than guess which
    numbers are sales and which are from the date.

    >>> p = build_prompt({"region": "West", "month": "2024-03", "orders": 10, "net_sales": 500.0, "avg_order": 50.0})
    >>> "Summarise" in p and "West" in p and "500.00" in p
    True
    """
    raise NotImplementedError


def health() -> dict[str, str]:
    """Return service health metadata.

    Return ``{"status": "ok", "service": service_name, "model": client.name}``.
    Read ``service_name`` from ``INSIGHTS_SERVICE_NAME`` (default ``harbor-insights``)
    and ``client`` from ``app.state.llm_client``. Do not call ``chat``.

    >>> health()["status"]
    'ok'
    """
    raise NotImplementedError
