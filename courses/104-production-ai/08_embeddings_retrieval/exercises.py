"""Exercises for lesson 104.08 — Embeddings & retrieval (RAG)."""

from __future__ import annotations

import numpy as np


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    """Return the cosine similarity between two 1-D vectors.

    Cosine similarity is ``dot(a, b) / (||a|| * ||b||)``.
    If either vector has zero norm, return ``0.0`` rather than NaN.

    >>> round(cosine(np.array([1.0, 0.0]), np.array([1.0, 0.0])), 4)
    1.0
    >>> round(cosine(np.array([1.0, 0.0]), np.array([0.0, 1.0])), 4)
    0.0
    """
    raise NotImplementedError


def chunk_text(text: str, size: int, overlap: int = 0) -> list[str]:
    """Split *text* into overlapping character chunks.

    - Raise ``ValueError`` if ``size <= 0`` or ``overlap < 0`` or ``overlap >= size``.
    - Return ``[]`` for empty or whitespace-only text.
    - Advance by ``step = size - overlap`` characters each iteration.
    - Stop once a chunk reaches the end of *text*.

    >>> chunk_text("abcdefghij", size=4, overlap=1)
    ['abcd', 'defg', 'ghij']
    """
    raise NotImplementedError


def top_k(query_vec: np.ndarray, matrix: np.ndarray, k: int) -> list[int]:
    """Return the indices of the *k* rows in *matrix* most similar to *query_vec*.

    - Similarity is cosine similarity (do not assume rows are already normalised).
    - Return indices ordered from highest similarity to lowest.
    - If *k* exceeds the number of rows, return all row indices.
    - If ``k <= 0`` or *matrix* has 0 rows, return ``[]``.

    >>> mat = np.array([[1.0, 0.0], [0.0, 1.0], [0.8, 0.6]])
    >>> top_k(np.array([1.0, 0.0]), mat, k=2)
    [0, 2]
    """
    raise NotImplementedError


def build_context(docs: list[str], idxs: list[int], max_chars: int) -> str:
    """Join selected documents into a single context string within *max_chars*.

    - Iterate through *idxs* in order, looking up ``docs[i]``.
    - Separate included documents with ``"\n---\n"``.
    - Stop adding documents once the next document would make the total length exceed *max_chars*.
    - If the very first document alone exceeds *max_chars*, truncate it to *max_chars*.
    - Return ``""`` if *idxs* is empty or ``max_chars <= 0``.

    >>> build_context(["alpha", "beta", "gamma"], [0, 2], max_chars=20)
    'alpha\n---\ngamma'
    """
    raise NotImplementedError
