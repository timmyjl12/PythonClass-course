"""Grader for 104.07 — LLM APIs & structured outputs."""

from __future__ import annotations

import pandas as pd
import pytest
from pydantic import BaseModel

from pyclass import data, llm


def test_build_messages__basic(ex) -> None:
    msgs = ex.build_messages("  Be brief. ", "  Hello  ")
    assert msgs == [
        {"role": "system", "content": "Be brief."},
        {"role": "user", "content": "Hello"},
    ]


def test_build_messages__empty_user_raises(ex) -> None:
    with pytest.raises(ValueError):
        ex.build_messages("System", "   ")


def test_estimate_tokens__basic(ex) -> None:
    assert ex.estimate_tokens("") == 0
    assert ex.estimate_tokens("hi") == 1
    assert ex.estimate_tokens("abcd" * 10) == 10


def test_summarise_orders_prompt__harbor_tiny(ex) -> None:
    orders = data.load("orders", size="tiny")
    prompt = ex.summarise_orders_prompt(orders)
    assert "summarise" in prompt.lower(), "Prompt should ask the model to summarise"
    completed = orders[orders["status"] == "completed"]
    assert str(len(completed)) in prompt
    assert f"{completed['net_sales'].sum():,.2f}" in prompt
    assert "@" not in prompt, "Do not include customer emails in prompts"


def test_summarise_orders_prompt__empty_df(ex) -> None:
    empty = pd.DataFrame(columns=["status", "net_sales"])
    prompt = ex.summarise_orders_prompt(empty)
    assert "0" in prompt and "0.00" in prompt


def test_parse_structured__extracts_model(ex) -> None:
    class RegionReport(BaseModel):
        region: str
        orders: int

    client = llm.MockLLM()
    out = ex.parse_structured(client, "region: West\norders: 19", RegionReport)
    assert isinstance(out, RegionReport)
    assert out == RegionReport(region="West", orders=19)
