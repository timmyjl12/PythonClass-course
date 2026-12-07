import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    import logging
    import os

    import marimo as mo
    import pandas as pd
    from fastapi import FastAPI, HTTPException, Query
    from fastapi.testclient import TestClient
    from pydantic import BaseModel

    from pyclass import data, llm
    from pyclass import lesson as L

    return (
        BaseModel,
        FastAPI,
        HTTPException,
        L,
        Query,
        TestClient,
        data,
        json,
        llm,
        logging,
        mo,
        os,
        pd,
    )


@app.cell
def _(L):
    L.header("104.11")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The course capstone: Harbor Insights API

    In this final lesson we combine everything from Tracks 101–104 into one small, production-shaped service:

    1. **Data layer** — load Harbor Goods `orders` and `stores` and compute deterministic KPIs.
    2. **AI layer** — turn those KPIs into a grounded prompt and ask an offline stand-in for a 2-sentence executive summary.
    3. **Web API** — expose `GET /health` and `GET /insights?region=&month=` with **FastAPI** and **pydantic** response models.
    4. **Operations** — configure via environment variables, emit structured logs, test with `TestClient`, and package with a **Dockerfile**.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Configuration via environment variables

    Twelve-factor services read configuration from the environment, never from hardcoded constants or committed secrets.
    Here we define a small `Settings` model with safe defaults for local development.
    """)
    return


@app.cell
def _(BaseModel, os):
    class Settings(BaseModel):
        service_name: str = "harbor-insights"
        data_size: str = "tiny"
        log_level: str = "INFO"

    def load_settings() -> Settings:
        return Settings(
            service_name=os.environ.get("INSIGHTS_SERVICE_NAME", "harbor-insights"),
            data_size=os.environ.get("INSIGHTS_DATA_SIZE", "tiny"),
            log_level=os.environ.get("INSIGHTS_LOG_LEVEL", "INFO"),
        )

    settings = load_settings()
    print("Loaded settings:", settings.model_dump())
    return Settings, settings


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Structured logging

    `print()` is fine for exploration, but production services use Python's `logging` module so logs carry timestamps,
    levels, and structured fields that log aggregators can search.
    """)
    return


@app.cell
def _(logging, settings):
    logger = logging.getLogger(settings.service_name)
    logger.setLevel(getattr(logging, settings.log_level.upper(), logging.INFO))
    if not logger.handlers:
        _handler = logging.StreamHandler()
        _handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
        logger.addHandler(_handler)

    logger.info("service_initialized data_size=%s", settings.data_size)
    print("Logger configured:", logger.name, "level=", logging.getLevelName(logger.level))
    return (logger,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Computing deterministic KPIs

    Never ask an LLM to do arithmetic over raw tables. Compute exact KPIs in pandas first, then hand the finished
    numbers to the model for narration.
    """)
    return


@app.cell
def _(data, pd, settings):
    orders_df = data.load("orders", size=settings.data_size)
    stores_df = data.load("stores", size=settings.data_size)

    def compute_kpis(
        orders: pd.DataFrame,
        stores: pd.DataFrame,
        region: str | None = None,
        month: str | None = None,
    ) -> dict:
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

    sample_kpis = compute_kpis(orders_df, stores_df)
    print("Overall KPIs:", sample_kpis)
    return compute_kpis, orders_df, stores_df


@app.cell
def _(mo, stores_df):
    _regions = ["all", *sorted(stores_df["region"].dropna().unique().tolist())]
    region_picker = mo.ui.dropdown(options=_regions, value="all", label="Region filter")
    region_picker
    return (region_picker,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Give the model labelled facts

    Put the KPI payload on its own JSON line. The capstone's offline mock reads the field
    names directly: digits in a month like `2025-04` can never be mistaken for sales.
    The same prompt asks a real model to use just the supplied numbers.
    """)
    return


@app.cell
def _(compute_kpis, json, llm, orders_df, region_picker, stores_df):
    def build_prompt(kpis: dict) -> str:
        """Ask for a two-sentence summary using only the labelled KPI data."""
        payload = {
            **kpis,
            "net_sales": f"{kpis['net_sales']:.2f}",
            "avg_order": f"{kpis['avg_order']:.2f}",
        }
        return (
            "Summarise Harbor Goods in two sentences using only these KPIs (USD):\n"
            + json.dumps(payload)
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

    _reg = None if region_picker.value == "all" else region_picker.value
    _kpis = compute_kpis(orders_df, stores_df, region=_reg)
    _prompt = build_prompt(_kpis)
    _summary = KpiMock().chat([{"role": "user", "content": _prompt}]).content
    print("KPIs:   ", _kpis)
    print("Prompt: ", _prompt)
    print("Summary:", _summary)
    return KpiMock, build_prompt


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Wiring the FastAPI service

    We wrap the KPI function and LLM call in a FastAPI app with typed response models:

    - `GET /health` returns `status` (`"ok"`), `service`, and `model`. It does not call the model.
    - `GET /insights?region=Northeast&month=2025-04` returns `{"kpis": {...}, "summary": "...", "model": "..."}`.
      `kpis` has `region`, `month`, `orders`, `net_sales`, and `avg_order`. Region matching ignores case,
      but the response echoes the supplied filter. Omitted filters are reported as `"all"`.
      An invalid `YYYY-MM` (months must be 01-12) returns 422. A valid slice with no completed
      orders returns 404. Neither error calls the model.

    Store the provider on `api.state.llm_client` so each request reads the current client.
    The demo uses the offline mock; tests can replace it with a fake that records the prompt.
    """)
    return


@app.cell
def _(
    BaseModel,
    FastAPI,
    HTTPException,
    KpiMock,
    Query,
    build_prompt,
    compute_kpis,
    logger,
    orders_df,
    settings,
    stores_df,
):
    class InsightsResponse(BaseModel):
        kpis: dict
        summary: str
        model: str

    api = FastAPI(title="Harbor Insights API", version="1.0.0")
    api.state.llm_client = KpiMock()

    @api.get("/health")
    def health() -> dict[str, str]:
        return {
            "status": "ok",
            "service": settings.service_name,
            "model": api.state.llm_client.name,
        }

    @api.get("/insights", response_model=InsightsResponse)
    def get_insights(
        region: str | None = None,
        month: str | None = Query(default=None, pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$"),
    ) -> InsightsResponse:
        kpis = compute_kpis(orders_df, stores_df, region=region, month=month)
        if not kpis["orders"]:
            raise HTTPException(status_code=404, detail="No completed orders match the filter.")
        client = api.state.llm_client
        result = client.chat([{"role": "user", "content": build_prompt(kpis)}])
        logger.info(
            "insights_served region=%s month=%s orders=%d provider=%s",
            kpis["region"],
            kpis["month"],
            kpis["orders"],
            client.name,
        )
        return InsightsResponse(kpis=kpis, summary=result.content, model=client.name)

    print("Registered routes:", [r.path for r in api.routes])
    return (api,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Testing with `TestClient`

    FastAPI's `TestClient` exercises the full ASGI stack in-process — no network sockets, no running server, and
    deterministic output thanks to the KPI mock. Check a real slice, an empty one, and a bad month.
    """)
    return


@app.cell
def _(TestClient, api):
    _client = TestClient(api)
    _r_health = _client.get("/health")
    _r_filtered = _client.get("/insights", params={"region": "Northeast", "month": "2025-04"})
    _r_empty = _client.get("/insights", params={"region": "Atlantis"})
    _r_bad = _client.get("/insights", params={"month": "2025-13"})
    print("/health ->", _r_health.status_code, _r_health.json())
    print("/insights (filtered) ->", _r_filtered.status_code, _r_filtered.json())
    print("/insights (empty slice) ->", _r_empty.status_code, _r_empty.json())
    print("/insights (bad month) ->", _r_bad.status_code, _r_bad.json())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · Packaging with Docker

    To deploy the service, package it in a slim multi-stage container with a built-in `HEALTHCHECK` pointing at `/health`.
    This notebook never calls a live model. If you explicitly swap in a live client for a
    deployment, supply credentials at runtime or via a secret manager, not in the image.
    """)
    return


@app.cell
def _():
    dockerfile_text = """FROM python:3.12-slim AS builder
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN pip install --no-cache-dir uv && uv sync --frozen --no-dev

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY src/ ./src/
ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"
CMD ["uvicorn", "harbor_insights.app:app", "--host", "0.0.0.0", "--port", "8000"]
"""
    print(dockerfile_text)
    return


@app.cell
def _(L):
    q_capstone = L.quiz(
        "Why does the Insights API compute KPIs in pandas before calling the LLM?",
        [
            "Because pandas is faster to import than FastAPI",
            "Because LLMs can hallucinate arithmetic; computing KPIs first keeps numbers exact and auditable",
            "Because FastAPI cannot return floats without pandas",
        ],
        answer="Because LLMs can hallucinate arithmetic; computing KPIs first keeps numbers exact and auditable",
        why="Deterministic code computes the facts; the LLM only narrates them.",
    )
    q_capstone.ui
    return (q_capstone,)


@app.cell
def _(q_capstone):
    q_capstone.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Baking PYCLASS_LLM_API_KEY into the Dockerfile with ENV",
                "Pass secrets at runtime (`docker run -e ...` or a secret manager) so they never enter image layers.",
            ),
            (
                "Calling a live LLM inside unit tests",
                "Inject an offline client in tests so you can inspect its prompt and verify the returned text.",
            ),
            (
                "Returning 200 OK on invalid query parameters",
                "Validate inputs (like `month=YYYY-MM`) and return 422 Unprocessable Entity on bad requests.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("104.11")
    return


if __name__ == "__main__":
    app.run()
