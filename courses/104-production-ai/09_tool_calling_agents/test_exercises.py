"""Grader for 104.09 Tool calling & agents."""

from __future__ import annotations

import pytest

from pyclass.llm import ChatResult, MockLLM, ToolCall


def _sample_top_products(n: int = 3) -> str:
    """Return the top selling products."""
    return f"top {n}: P1, P2, P3"


def _sample_get_sales(region: str, month: str) -> str:
    """Return net sales for a region and month."""
    return f"{region} {month}: $4,200.00"


def test_tool_schema(ex) -> None:
    schema = ex.tool_schema(_sample_get_sales)
    assert schema["type"] == "function"
    fn = schema["function"]
    assert fn["name"] == "_sample_get_sales"
    assert "net sales" in fn["description"].lower()
    params = fn["parameters"]
    assert params["type"] == "object"
    assert params["properties"]["region"]["type"] == "string"
    assert params["properties"]["month"]["type"] == "string"
    assert set(params["required"]) == {"region", "month"}


def test_tool_schema__optional_default(ex) -> None:
    schema = ex.tool_schema(_sample_top_products)
    params = schema["function"]["parameters"]
    assert params["properties"]["n"]["type"] == "integer"
    assert params["required"] == []


def test_dispatch(ex) -> None:
    tools = {"top_products": _sample_top_products}
    call = ToolCall(name="top_products", arguments={"n": 2})
    out = ex.dispatch(call, tools)
    assert out == "top 2: P1, P2, P3"


def test_dispatch__unknown_tool_blocked(ex) -> None:
    call = ToolCall(name="delete_database", arguments={})
    with pytest.raises(ValueError, match="Unknown tool"):
        ex.dispatch(call, {"top_products": _sample_top_products})


def test_run_agent(ex) -> None:
    def top_products(n: int = 3) -> str:
        """Return best selling products."""
        return f"top {n}: Kettle, Tongs"

    out = ex.run_agent(
        MockLLM(),
        "What are the top 2 selling products?",
        {"top_products": top_products},
        max_steps=4,
    )
    assert "Kettle" in out and "Tongs" in out


def test_run_agent__respects_max_steps(ex) -> None:
    class LoopingLLM:
        def chat(self, messages, tools=None, **kwargs):
            return ChatResult("", tool_calls=[ToolCall("ping", {})])

    with pytest.raises(RuntimeError, match="max_steps"):
        ex.run_agent(LoopingLLM(), "ping", {"ping": lambda: "pong"}, max_steps=2)
