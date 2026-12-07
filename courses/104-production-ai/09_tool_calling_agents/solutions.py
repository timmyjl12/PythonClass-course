"""Reference solutions for 104.09 — Tool calling & agents."""

from __future__ import annotations

import inspect
import json
from collections.abc import Callable
from typing import Any

from pyclass.llm import ToolCall

_JSON_TYPES: dict[Any, str] = {
    int: "integer",
    "int": "integer",
    float: "number",
    "float": "number",
    bool: "boolean",
    "bool": "boolean",
    str: "string",
    "str": "string",
}


def tool_schema(func: Callable[..., Any]) -> dict[str, Any]:
    """Build an OpenAI-style function tool schema from a Python callable."""
    sig = inspect.signature(func)
    doc = inspect.getdoc(func) or ""
    description = doc.splitlines()[0].strip() if doc else ""

    properties: dict[str, dict[str, str]] = {}
    required: list[str] = []

    for name, param in sig.parameters.items():
        json_type = _JSON_TYPES.get(param.annotation, "string")
        properties[name] = {"type": json_type}
        if param.default is inspect.Parameter.empty:
            required.append(name)

    return {
        "type": "function",
        "function": {
            "name": func.__name__,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        },
    }


def dispatch(tool_call: ToolCall, tools: dict[str, Callable[..., Any]]) -> str:
    """Safely execute an allow-listed tool call and return its result as a string."""
    if tool_call.name not in tools:
        raise ValueError(f"Unknown tool: {tool_call.name}")
    result = tools[tool_call.name](**tool_call.arguments)
    if isinstance(result, str):
        return result
    return json.dumps(result, sort_keys=True)


def run_agent(
    llm: Any,
    question: str,
    tools: dict[str, Callable[..., Any]],
    max_steps: int = 4,
) -> str:
    """Run a bounded tool-calling agent loop and return the final answer text."""
    if max_steps < 1:
        raise ValueError("max_steps must be at least 1")

    schemas = [tool_schema(fn) for fn in tools.values()]
    messages: list[dict[str, str]] = [
        {
            "role": "system",
            "content": "You are a Harbor Goods sales assistant. Use tools to answer with real data.",
        },
        {"role": "user", "content": question},
    ]

    for _ in range(max_steps):
        res = llm.chat(messages, tools=schemas)
        if not res.tool_calls:
            return res.content
        for call in res.tool_calls:
            output = dispatch(call, tools)
            messages.append({"role": "tool", "content": output})

    raise RuntimeError(f"Agent exceeded max_steps={max_steps}")
