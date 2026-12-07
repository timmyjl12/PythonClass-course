"""Grader for lesson 104.11 — Capstone: Harbor Insights API."""

from __future__ import annotations

import json
from decimal import Decimal
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from pyclass import data


@pytest.fixture(scope="module")
def harbor():
    return data.load("orders", size="tiny"), data.load("stores", size="tiny")


def expected_kpis(harbor, region=None, month=None):
    orders, stores = harbor
    region_by_store = dict(zip(stores["store_id"], stores["region"], strict=True))
    amounts = [
        Decimal(str(row.net_sales))
        for row in orders.itertuples(index=False)
        if row.status == "completed"
        and (
            region is None or region_by_store.get(row.store_id, "").casefold() == region.casefold()
        )
        and (month is None or row.order_date.strftime("%Y-%m") == month)
    ]
    total = sum(amounts)
    return {
        "region": region if region is not None else "all",
        "month": month if month is not None else "all",
        "orders": len(amounts),
        "net_sales": float(round(total, 2)),
        "avg_order": float(round(total / len(amounts), 2)) if amounts else 0.0,
    }


@pytest.mark.parametrize(
    ("region", "month"),
    [(None, None), ("northeast", "2025-04"), ("Online", "2025-12"), ("Atlantis", "2025-04")],
)
def test_compute_kpis(ex, harbor, region, month) -> None:
    assert ex.compute_kpis(*harbor, region=region, month=month) == expected_kpis(
        harbor, region, month
    )


def prompt_kpis(prompt: str) -> dict:
    assert "summarise" in prompt.lower()
    return json.loads(prompt.splitlines()[-1])


def test_build_prompt(ex) -> None:
    kpis = {
        "region": "Northeast",
        "month": "2024-06",
        "orders": 15,
        "net_sales": 1250.5,
        "avg_order": 83.37,
    }
    assert prompt_kpis(ex.build_prompt(kpis)) == {
        **kpis,
        "net_sales": "1250.50",
        "avg_order": "83.37",
    }


@pytest.fixture
def fake_llm(ex, monkeypatch):
    class FakeLLM:
        name = "test-provider"
        summary = "Sentinel: this exact text came from the injected model."

        def __init__(self):
            self.calls = []

        def chat(self, messages):
            self.calls.append(messages)
            return SimpleNamespace(content=self.summary)

    fake = FakeLLM()
    monkeypatch.setattr(ex.app.state, "llm_client", fake, raising=False)
    return fake


def test_health(ex, fake_llm, monkeypatch) -> None:
    monkeypatch.delenv("INSIGHTS_SERVICE_NAME", raising=False)
    assert ex.health() == {"status": "ok", "service": "harbor-insights", "model": fake_llm.name}
    assert not fake_llm.calls, "Health should not make a model request"


def test_app__health_endpoint(ex, fake_llm, monkeypatch) -> None:
    monkeypatch.setenv("INSIGHTS_SERVICE_NAME", "test-insights")
    response = TestClient(ex.app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "test-insights", "model": fake_llm.name}
    assert not fake_llm.calls


@pytest.mark.parametrize(
    ("region", "month"), [(None, None), ("northeast", "2025-04"), ("Online", "2025-12")]
)
def test_app__kpi_values_and_model_summary(ex, harbor, fake_llm, region, month) -> None:
    # Northeast April includes a cancelled order with revenue: it must not contribute.
    expected = expected_kpis(harbor, region, month)
    params = {
        key: value for key, value in {"region": region, "month": month}.items() if value is not None
    }
    response = TestClient(ex.app).get("/insights", params=params)
    assert response.status_code == 200, response.text
    assert response.json() == {
        "kpis": expected,
        "summary": fake_llm.summary,
        "model": fake_llm.name,
    }
    assert len(fake_llm.calls) == 1, "Send the computed KPIs to the injected model once"
    user_messages = [msg["content"] for msg in fake_llm.calls[0] if msg["role"] == "user"]
    assert len(user_messages) == 1
    assert prompt_kpis(user_messages[0]) == {
        **expected,
        "net_sales": f"{expected['net_sales']:.2f}",
        "avg_order": f"{expected['avg_order']:.2f}",
    }


@pytest.mark.parametrize(
    ("params", "status"),
    [
        ({"region": "Atlantis", "month": "2025-04"}, 404),
        ({"month": "2025-13"}, 422),
        ({"month": ""}, 422),
    ],
)
def test_app__invalid_or_empty_slice(ex, fake_llm, params, status) -> None:
    response = TestClient(ex.app).get("/insights", params=params)
    assert response.status_code == status, response.text
    if status == 404:
        assert response.json() == {"detail": "No completed orders match the filter."}
    assert not fake_llm.calls, "Don't send empty or invalid requests to the model"
