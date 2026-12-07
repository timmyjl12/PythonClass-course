"""Reference solutions for Lesson 104.07 — LLM APIs & structured outputs."""

from __future__ import annotations

from typing import Any, TypeVar

import pandas as pd
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def build_messages(system: str, user: str) -> list[dict[str, str]]:
    """Build a two-message chat payload with ``system`` and ``user`` roles."""
    clean_system = system.strip()
    clean_user = user.strip()
    if not clean_user:
        raise ValueError("user message must not be empty")
    return [
        {"role": "system", "content": clean_system},
        {"role": "user", "content": clean_user},
    ]


def estimate_tokens(text: str) -> int:
    """Estimate token count for English text (~4 characters per token)."""
    if not text:
        return 0
    return max(1, round(len(text) / 4))


def summarise_orders_prompt(df: pd.DataFrame) -> str:
    """Build a grounded, PII-free prompt asking an LLM to summarise order KPIs."""
    completed = df[df["status"] == "completed"]
    count = len(completed)
    net_sales = float(completed["net_sales"].sum()) if count else 0.0
    aov = net_sales / count if count else 0.0
    return (
        f"Summarise Harbor Goods performance: "
        f"{count} completed orders, "
        f"net sales ${net_sales:,.2f}, "
        f"average order value ${aov:,.2f}. "
        f"Write two concise sentences."
    )


def parse_structured[T: BaseModel](llm: Any, text: str, model: type[T]) -> T:
    """Ask ``llm`` to extract a validated pydantic ``model`` instance from ``text``."""
    messages = build_messages(
        "Extract the requested fields accurately from the input text.",
        text,
    )
    result = llm.chat(messages, response_model=model)
    if result.parsed is None:
        raise ValueError("LLM did not return a parsed model")
    return result.parsed
