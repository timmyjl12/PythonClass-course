"""Exercises for 104.09 — Tool calling & agents."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from pyclass.llm import ToolCall


def tool_schema(func: Callable[..., Any]) -> dict[str, Any]:
    """Build an OpenAI-style function tool schema from a typed Python function.

    Inspect ``func.__name__``, ``func.__doc__`` (first non-empty line as
    description, or ``""``), and ``inspect.signature(func)``:

    - Map parameter annotations: ``int`` -> ``"integer"``, ``float`` ->
      ``"number"``, ``bool`` -> ``"boolean"``, anything else (including
      unannotated) -> ``"string"``.
    - Parameters without a default value go in ``required``.

    Return::

        {
            "type": "function",
            "function": {
                "name": func.__name__,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": {param_name: {"type": json_type}, ...},
                    "required": [...],
                },
            },
        }

    >>> def top_products(n: int = 3) -> str:
    ...     '''Return the top selling products.'''
    ...     return ''
    >>> s = tool_schema(top_products)
    >>> s['function']['name'], s['function']['parameters']['properties']['n']
    ('top_products', {'type': 'integer'})
    """
    raise NotImplementedError


def dispatch(tool_call: ToolCall, tools: dict[str, Callable[..., Any]]) -> str:
    """Safely execute an allow-listed tool and return its result as a string.

    - Only call functions present in ``tools`` (allow-list). If
      ``tool_call.name`` is not in ``tools``, raise ``KeyError``.
    - Call ``tools[tool_call.name](**tool_call.arguments)`` and return
      ``str(result)``.

    >>> dispatch(ToolCall('add', {'a': 2, 'b': 3}), {'add': lambda a, b: a + b})
    '5'
    """
    raise NotImplementedError


def run_agent(
    llm: Any,
    question: str,
    tools: dict[str, Callable[..., Any]],
    max_steps: int = 4,
) -> str:
    """Run a bounded tool-calling agent loop.

    1. Build ``schemas = [tool_schema(fn) for fn in tools.values()]``.
    2. Start ``messages = [{"role": "user", "content": question}]``.
    3. Loop up to ``max_steps`` times (raise ``ValueError`` if ``max_steps < 1``):
       - Call ``res = llm.chat(messages, tools=schemas)``.
       - If ``res.tool_calls`` is empty, return ``res.content``.
       - Otherwise, for each ``call`` in ``res.tool_calls``, run
         ``dispatch(call, tools)`` and append
         ``{"role": "tool", "name": call.name, "content": output}``
         to ``messages``.
    4. If the loop finishes without a final answer, raise ``RuntimeError``.

    >>> from pyclass.llm import MockLLM
    >>> run_agent(MockLLM(), 'What are the top 2 products?', {'top_products': lambda n=2: f'top {n}'})
    'Based on the data: top 2'
    """
    raise NotImplementedError
