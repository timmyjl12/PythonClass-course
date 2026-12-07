"""LLM access for the 104 lessons (decision D7).

By default ``get_client()`` returns :class:`MockLLM`. It is deterministic, offline and free, so lessons and graders
always run the same way. To use a real OpenAI-compatible provider, set all three environment variables (never put
keys in code):

    PYCLASS_LLM_BASE_URL   e.g. https://api.openai.com/v1  (or any OpenAI-compatible gateway)
    PYCLASS_LLM_API_KEY
    PYCLASS_LLM_MODEL      e.g. gpt-4o-mini

Both clients expose the same small interface:

    client.chat(messages, response_model=None, tools=None, temperature=0.0) -> ChatResult
    client.embed(texts) -> numpy.ndarray   (rows are L2-normalised)
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass, field
from typing import Any

import numpy as np

Message = dict[str, str]
EMBED_DIM = 256


@dataclass
class ToolCall:
    name: str
    arguments: dict[str, Any]


@dataclass
class ChatResult:
    content: str
    parsed: Any = None
    tool_calls: list[ToolCall] = field(default_factory=list)
    prompt_tokens: int = 0
    completion_tokens: int = 0


def estimate_tokens(text: str) -> int:
    """Rough token estimate (~4 characters per token for English). Good enough for budgeting."""
    return max(1, round(len(text) / 4)) if text else 0


def _tokens(messages: list[Message]) -> int:
    return sum(estimate_tokens(m.get("content", "")) + 4 for m in messages)


# ---------------------------------------------------------------------------- mock provider

_WORD = re.compile(r"[a-z0-9]+")


class MockLLM:
    """A deterministic stand-in for an LLM, good enough to teach the *plumbing*.

    - ``chat`` answers a few Harbor-style questions with rules, and echoes otherwise.
    - With ``response_model`` it fills a pydantic model from ``key: value`` pairs and numbers found in the prompt.
    - With ``tools`` it asks for the first tool whose name or description words appear in the question. Once the
      conversation holds a ``tool`` message, it answers using that result.
    - ``embed`` uses the hashing trick: similar words give similar vectors.
    """

    name = "mock"

    def chat(
        self,
        messages: list[Message],
        response_model: Any = None,
        tools: list[dict] | None = None,
        temperature: float = 0.0,
    ) -> ChatResult:
        if not messages:
            raise ValueError("messages must not be empty")
        user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
        tool_msgs = [m for m in messages if m["role"] == "tool"]
        if tools and not tool_msgs:
            call = self._pick_tool(user, tools)
            if call:
                return ChatResult("", tool_calls=[call], prompt_tokens=_tokens(messages))
        if tool_msgs:
            content = f"Based on the data: {tool_msgs[-1]['content']}"
        else:
            content = self._answer(user)
        parsed = (
            self._fill(response_model, "\n".join(m["content"] for m in messages))
            if response_model
            else None
        )
        if parsed is not None:
            content = parsed.model_dump_json()
        return ChatResult(
            content,
            parsed=parsed,
            prompt_tokens=_tokens(messages),
            completion_tokens=estimate_tokens(content),
        )

    @staticmethod
    def _answer(user: str) -> str:
        low = user.lower()
        if "summar" in low:
            nums = re.findall(r"\$?\d[\d,]*\.?\d*", user)
            head = ", ".join(nums[:3]) if nums else "the figures provided"
            return f"Summary: performance is driven by {head}. The trend should be monitored next period."
        if "hello" in low or "hi " in low:
            return "Hello! I am the offline mock model."
        return f"(mock) You asked: {user.strip()[:200]}"

    @staticmethod
    def _pick_tool(user: str, tools: list[dict]) -> ToolCall | None:
        words = set(_WORD.findall(user.lower()))
        best, score = None, 0
        for t in tools:
            fn = t.get("function", t)
            vocab = set(
                _WORD.findall(
                    (fn["name"].replace("_", " ") + " " + fn.get("description", "")).lower()
                )
            )
            s = len(words & vocab)
            if s > score:
                best, score = fn, s
        if not best:
            return None
        props = best.get("parameters", {}).get("properties", {})
        args: dict[str, Any] = {}
        for pname, spec in props.items():
            kind = spec.get("type")
            if "enum" in spec:
                hit = next((v for v in spec["enum"] if str(v).lower() in user.lower()), None)
                if hit is not None:
                    args[pname] = hit
            elif kind == "integer":
                m = re.search(r"\b(\d+)\b", user)
                if m:
                    args[pname] = int(m.group(1))
            elif kind == "string":
                m = re.search(rf"{pname}\s*[:=]\s*([\w-]+)", user, re.I) or re.search(
                    r"\b(\d{4}-\d{2})\b", user
                )
                if m:
                    args[pname] = m.group(1)
        return ToolCall(best["name"], args)

    @staticmethod
    def _fill(model: Any, text: str) -> Any:
        fields = model.model_fields
        values: dict[str, Any] = {}
        for name, info in fields.items():
            m = re.search(rf"{name}\s*[:=]\s*\"?([^\n,\"]+)\"?", text, re.I)
            if m:
                values[name] = m.group(1).strip()
                continue
            ann = getattr(info.annotation, "__name__", str(info.annotation))
            if ann in {"int", "float"}:
                n = re.search(r"-?\d+(?:\.\d+)?", text)
                if n:
                    values[name] = n.group(0)
            elif ann == "str":
                values[name] = text.strip().splitlines()[-1][:200] if text.strip() else ""
            elif ann == "bool":
                values[name] = "yes" in text.lower() or "true" in text.lower()
        return model.model_validate(values)

    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), EMBED_DIM))
        for i, t in enumerate(texts):
            for w in _WORD.findall(t.lower()):
                h = int.from_bytes(hashlib.blake2b(w.encode(), digest_size=8).digest(), "little")
                out[i, h % EMBED_DIM] += 1.0 if (h >> 32) & 1 else -1.0
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.where(norms == 0, 1, norms)


# ----------------------------------------------------------------------- real provider (opt-in)


class OpenAICompatibleLLM:
    """Minimal OpenAI-compatible client over httpx (no SDK dependency). Opt-in via environment variables."""

    def __init__(
        self, base_url: str, api_key: str, model: str, embed_model: str | None = None
    ) -> None:
        import httpx

        self.name = model
        self.model = model
        self.embed_model = embed_model or os.environ.get(
            "PYCLASS_LLM_EMBED_MODEL", "text-embedding-3-small"
        )
        self._http = httpx.Client(
            base_url=base_url.rstrip("/"),
            timeout=60,
            headers={"Authorization": f"Bearer {api_key}"},
        )

    def chat(
        self,
        messages: list[Message],
        response_model: Any = None,
        tools: list[dict] | None = None,
        temperature: float = 0.0,
    ) -> ChatResult:
        body: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }
        if tools:
            body["tools"] = tools
        if response_model is not None:
            body["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": response_model.__name__,
                    "schema": response_model.model_json_schema(),
                },
            }
        r = self._http.post("/chat/completions", json=body)
        r.raise_for_status()
        payload = r.json()
        msg = payload["choices"][0]["message"]
        calls = [
            ToolCall(c["function"]["name"], json.loads(c["function"]["arguments"] or "{}"))
            for c in msg.get("tool_calls") or []
        ]
        content = msg.get("content") or ""
        parsed = (
            response_model.model_validate_json(content)
            if response_model is not None and content
            else None
        )
        usage = payload.get("usage", {})
        return ChatResult(
            content, parsed, calls, usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)
        )

    def embed(self, texts: list[str]) -> np.ndarray:
        r = self._http.post("/embeddings", json={"model": self.embed_model, "input": texts})
        r.raise_for_status()
        arr = np.array([d["embedding"] for d in r.json()["data"]], dtype=float)
        return arr / np.linalg.norm(arr, axis=1, keepdims=True)


def get_client() -> MockLLM | OpenAICompatibleLLM:
    """MockLLM unless all of PYCLASS_LLM_BASE_URL / _API_KEY / _MODEL are set."""
    base, key, model = (
        os.environ.get(f"PYCLASS_LLM_{k}") for k in ("BASE_URL", "API_KEY", "MODEL")
    )
    if base and key and model:
        return OpenAICompatibleLLM(base, key, model)
    return MockLLM()
