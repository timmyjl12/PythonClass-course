"""Grader for 104.08 — Embeddings & retrieval (RAG)."""

from __future__ import annotations

import numpy as np
import pytest

from pyclass import llm


def test_cosine__identical_and_orthogonal(ex) -> None:
    a = np.array([1.0, 0.0, 0.0])
    b = np.array([0.0, 1.0, 0.0])
    assert ex.cosine(a, a) == pytest.approx(1.0)
    assert ex.cosine(a, b) == pytest.approx(0.0)
    assert ex.cosine(a, -a) == pytest.approx(-1.0)


def test_cosine__zero_vector_returns_zero(ex) -> None:
    z = np.zeros(4)
    v = np.array([1.0, 2.0, 3.0, 4.0])
    assert ex.cosine(z, v) == 0.0
    assert ex.cosine(v, z) == 0.0


def test_chunk_text__overlapping_chunks(ex) -> None:
    chunks = ex.chunk_text("abcdefghij", size=4, overlap=1)
    assert chunks == ["abcd", "defg", "ghij"]


def test_chunk_text__empty_and_validation(ex) -> None:
    assert ex.chunk_text("", size=10, overlap=2) == []
    with pytest.raises(ValueError):
        ex.chunk_text("hello", size=0)
    with pytest.raises(ValueError):
        ex.chunk_text("hello", size=4, overlap=4)
    with pytest.raises(ValueError):
        ex.chunk_text("hello", size=4, overlap=-1)


def test_top_k__orders_by_similarity(ex) -> None:
    client = llm.MockLLM()
    docs = [
        "Waterproof hiking tent for camping",
        "Stainless steel espresso kettle",
        "Lightweight camping tent rainfly",
    ]
    matrix = client.embed(docs)
    q = client.embed(["camping tent"])[0]
    idxs = ex.top_k(q, matrix, k=2)
    assert len(idxs) == 2
    assert set(idxs) == {0, 2}, f"Expected camping tent docs (0 and 2), got {idxs}"


def test_top_k__handles_k_bounds(ex) -> None:
    matrix = np.eye(3)
    q = np.array([0.0, 1.0, 0.0])
    assert ex.top_k(q, matrix, k=0) == []
    assert ex.top_k(q, matrix, k=10)[0] == 1
    assert len(ex.top_k(q, matrix, k=10)) == 3


def test_build_context__respects_budget(ex) -> None:
    docs = ["Alpha", "Beta", "Gamma"]
    ctx = ex.build_context(docs, [0, 1, 2], max_chars=12)
    assert ctx == "Alpha\n\nBeta"
    assert len(ctx) <= 12


def test_build_context__first_doc_truncated_if_needed(ex) -> None:
    docs = ["A very long product description"]
    ctx = ex.build_context(docs, [0], max_chars=10)
    assert ctx == "A very lon"
    assert ex.build_context(docs, [], max_chars=50) == ""
