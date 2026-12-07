"""Exercises for 104.07 — LLM APIs & structured outputs."""

from __future__ import annotations

from typing import Any, TypeVar

import pandas as pd
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def build_messages(system: str, user: str) -> list[dict[str, str]]:
    """Build a two-turn chat message list with ``system`` and ``user`` roles.

    Strip leading/trailing whitespace from both strings. Raise ``ValueError`` if
    ``user`` is empty after stripping. If ``system`` is empty after stripping,
    omit the system message and return only the user message.

    >>> build_messages("Be brief.", "Hi")
    [{'role': 'system', 'content': 'Be brief.'}, {'role': 'user', 'content': 'Hi'}]
    """
    raise NotImplementedError


def estimate_tokens(text: str) -> int:
    """Estimate token count for English text (~4 characters per token).

    Return ``0`` for an empty string, otherwise ``max(1, round(len(text) / 4))``.

    >>> estimate_tokens("")
    0
    >>> estimate_tokens("Hello world!")
    3
    """
    raise NotImplementedError


def summarise_orders_prompt(df: pd.DataFrame) -> str:
    """Build a safe, aggregated prompt asking an LLM to summarise orders.

    Filter to rows where ``status == 'completed'`` (if a ``status`` column exists).
    Compute:
    - completed order count
    - total ``net_sales`` (formatted to 2 decimal places with a leading ``$``)
    - average ``net_sales`` per order (0.00 if no completed orders)

    The returned string must contain the word ``Summarise`` and those three figures,
    and must never include individual customer IDs, emails, or order IDs.

    >>> import pandas as pd
    >>> sample = pd.DataFrame({"status": ["completed"], "net_sales": [120.0]})
    >>> "120.00" in summarise_orders_prompt(sample)
    True
    """
    raise NotImplementedError


def parse_structured[T: BaseModel](llm: Any, text: str, model: type[T]) -> T:
    """Ask ``llm`` to extract a validated pydantic ``model`` instance from ``text``.

    Send a system message instructing the model to extract structured fields and
    a user message containing ``text``, passing ``response_model=model`` to
    ``llm.chat(...)``. Return ``result.parsed``, raising ``ValueError`` if it is
    ``None``.

    >>> from pydantic import BaseModel
    >>> from pyclass.llm import MockLLM
    >>> class KPI(BaseModel):
    ...     region: str
    ...     orders: int
    >>> parse_structured(MockLLM(), "region: West\norders: 12", KPI)
    KPI(region='West', orders=12)
    """
    raise NotImplementedError
