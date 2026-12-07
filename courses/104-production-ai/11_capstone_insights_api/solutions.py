"""Reference solutions for lesson 104.11 — Capstone: Harbor Insights API."""

from __future__ import annotations

import json
import logging
import os
from typing import Any

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from pyclass import data, llm

logger = logging.getLogger("harbor.insights")


def compute_kpis(
    orders: pd.DataFrame,
    stores: pd.DataFrame,
    region: str | None = None,
    month: str | None = None,
) -> dict[str, Any]:
    """Compute completed-order KPIs, optionally filtered by region and YYYY-MM month."""
    df = orders[orders["status"] == "completed"].merge(
        stores[["store_id", "region"]], on="store_id", how="left"
    )
    if region is not None:
        df = df[df["region"].str.casefold().eq(region.casefold())]
    if month is not None:
        df = df[pd.to_datetime(df["order_date"]).dt.strftime("%Y-%m").eq(month)]

    count = len(df)
    total = float(df["net_sales"].sum())
    return {
        "region": region if region is not None else "all",
        "month": month if month is not None else "all",
        "orders": count,
        "net_sales": round(total, 2),
        "avg_order": round(total / count, 2) if count else 0.0,
    }


def build_prompt(kpis: dict[str, Any]) -> str:
    """Ask for a two-sentence summary using only the labelled KPI data."""
    payload = {
        **kpis,
        "net_sales": f"{kpis['net_sales']:.2f}",
        "avg_order": f"{kpis['avg_order']:.2f}",
    }
    return "Summarise Harbor Goods in two sentences using only these KPIs (USD):\n" + json.dumps(
        payload
    )


class KpiMock:
    """Offline stand-in that reads named fields, not arbitrary numbers in the prompt."""

    name = "mock"

    def chat(self, messages: list[dict[str, str]]) -> llm.ChatResult:
        values = json.loads(messages[-1]["content"].splitlines()[-1])
        return llm.ChatResult(
            f"{values['orders']} completed orders brought in ${values['net_sales']}. "
            f"The average order was ${values['avg_order']}."
        )


class InsightsResponse(BaseModel):
    kpis: dict[str, Any]
    summary: str
    model: str


InsightsResponse.model_rebuild()

_ORDERS = data.load("orders", size="tiny")
_STORES = data.load("stores", size="tiny")

app = FastAPI(title="Harbor Insights API", version="1.0.0")
app.state.llm_client = KpiMock()


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": os.environ.get("INSIGHTS_SERVICE_NAME", "harbor-insights"),
        "model": app.state.llm_client.name,
    }


@app.get("/insights", response_model=InsightsResponse)
def get_insights(
    region: str | None = None,
    month: str | None = Query(default=None, pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$"),
) -> InsightsResponse:
    kpis = compute_kpis(_ORDERS, _STORES, region=region, month=month)
    if not kpis["orders"]:
        raise HTTPException(status_code=404, detail="No completed orders match the filter.")
    client = app.state.llm_client
    result = client.chat([{"role": "user", "content": build_prompt(kpis)}])
    logger.info(
        "insights_served region=%s month=%s orders=%d provider=%s",
        kpis["region"],
        kpis["month"],
        kpis["orders"],
        client.name,
    )
    return InsightsResponse(kpis=kpis, summary=result.content, model=client.name)
