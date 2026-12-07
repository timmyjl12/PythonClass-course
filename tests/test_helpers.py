"""Shared lesson helpers: MockLLM determinism, Spark guard, lesson widgets."""

from __future__ import annotations

import numpy as np
import pytest
from pydantic import BaseModel

from pyclass import lesson as L
from pyclass import llm, spark


def test_get_client_defaults_to_mock(monkeypatch: pytest.MonkeyPatch) -> None:
    for k in ("BASE_URL", "API_KEY", "MODEL"):
        monkeypatch.delenv(f"PYCLASS_LLM_{k}", raising=False)
    assert isinstance(llm.get_client(), llm.MockLLM)


def test_mock_chat_is_deterministic() -> None:
    m = llm.MockLLM()
    msgs = [{"role": "user", "content": "Summarise: net sales $1,200 and 40 orders"}]
    a, b = m.chat(msgs), m.chat(msgs)
    assert a.content == b.content and "$1,200" in a.content
    assert a.prompt_tokens > 0


def test_mock_structured_output() -> None:
    class Kpi(BaseModel):
        region: str
        orders: int

    res = llm.MockLLM().chat(
        [{"role": "user", "content": "region: Northeast\norders: 42"}], response_model=Kpi
    )
    assert res.parsed == Kpi(region="Northeast", orders=42)


def test_mock_tool_calling_round_trip() -> None:
    tools = [
        {
            "type": "function",
            "function": {
                "name": "top_products",
                "description": "best selling products",
                "parameters": {"type": "object", "properties": {"n": {"type": "integer"}}},
            },
        }
    ]
    m = llm.MockLLM()
    first = m.chat(
        [{"role": "user", "content": "What are the top 3 selling products?"}], tools=tools
    )
    assert first.tool_calls and first.tool_calls[0].name == "top_products"
    assert first.tool_calls[0].arguments == {"n": 3}
    second = m.chat(
        [{"role": "user", "content": "q"}, {"role": "tool", "content": "P1, P2, P3"}], tools=tools
    )
    assert "P1, P2, P3" in second.content and not second.tool_calls


def test_mock_embeddings_similarity() -> None:
    v = llm.MockLLM().embed(["red camping tent", "camping tent red", "stainless steel kettle"])
    assert v.shape == (3, llm.EMBED_DIM)
    np.testing.assert_allclose(np.linalg.norm(v, axis=1), 1.0)
    assert v[0] @ v[1] > v[0] @ v[2]


def test_spark_guard_never_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(spark, "why_unavailable", lambda: "no java")
    spark.get_spark.cache_clear()
    assert spark.get_spark("t") is None


def test_quiz_rejects_bad_answer() -> None:
    with pytest.raises(ValueError):
        L.quiz("q", ["a", "b"], answer="c", why="w")
