"""Reference solutions for lesson 104.08 — Embeddings & retrieval (RAG)."""

from __future__ import annotations

import numpy as np


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    a_arr = np.asarray(a, dtype=float)
    b_arr = np.asarray(b, dtype=float)
    denom = float(np.linalg.norm(a_arr) * np.linalg.norm(b_arr))
    if denom == 0.0:
        return 0.0
    return float(np.dot(a_arr, b_arr) / denom)


def chunk_text(text: str, size: int, overlap: int = 0) -> list[str]:
    if size <= 0:
        raise ValueError("size must be positive")
    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must satisfy 0 <= overlap < size")
    if not text:
        return []
    step = size - overlap
    chunks: list[str] = []
    for start in range(0, len(text), step):
        chunk = text[start : start + size]
        chunks.append(chunk)
        if start + size >= len(text):
            break
    return chunks


def top_k(query_vec: np.ndarray, matrix: np.ndarray, k: int) -> list[int]:
    if k <= 0 or len(matrix) == 0:
        return []
    q = np.asarray(query_vec, dtype=float)
    m = np.asarray(matrix, dtype=float)
    scores = [cosine(q, row) for row in m]
    ranked = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
    return ranked[: min(k, len(ranked))]


def build_context(docs: list[str], idxs: list[int], max_chars: int) -> str:
    parts: list[str] = []
    used = 0
    sep = "\n\n"
    for idx in idxs:
        doc = docs[idx]
        if not parts:
            if len(doc) <= max_chars:
                parts.append(doc)
                used = len(doc)
            elif max_chars > 0:
                parts.append(doc[:max_chars])
                break
            else:
                break
        else:
            added = len(doc) + len(sep)
            if used + added > max_chars:
                break
            parts.append(doc)
            used += added
    return sep.join(parts)
