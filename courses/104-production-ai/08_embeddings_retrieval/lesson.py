import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import numpy as np

    from pyclass import data, llm
    from pyclass import lesson as L

    return L, data, llm, mo, np


@app.cell
def _(L):
    L.header("104.08")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why retrieval beats stuffing the prompt

    An LLM has a fixed context window and knows nothing about Harbor Goods Co.'s private catalog unless you put it in
    the prompt. Passing all 5,000 products on every question is slow, expensive, and noisy.

    **Retrieval-Augmented Generation (RAG)** solves this in two steps:

    1. **Retrieve** the handful of relevant documents or passages using **embeddings**.
    2. **Generate** an answer by passing only those retrieved passages to the chat model.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Embeddings: turning text into vectors

    An **embedding** maps a piece of text to a fixed-length vector of numbers so that texts with similar meaning land
    close together in vector space.

    `MockLLM.embed(texts)` uses the **hashing trick**: each word hashes to a bucket in a 256-dimensional vector and
    the result is L2-normalised (unit length). Real embedding models capture synonyms and semantics too, but the
    downstream math — cosine similarity, top-k search, context packing — is identical.
    """)
    return


@app.cell
def _(llm, np):
    client = llm.MockLLM()
    _texts = [
        "waterproof rain jacket outerwear",
        "rain jacket for wet weather",
        "stainless steel kitchen tongs",
    ]
    _vecs = client.embed(_texts)
    print("Shape:", _vecs.shape)
    print("Row norms:", np.round(np.linalg.norm(_vecs, axis=1), 4))
    print("Sim(0, 1):", round(float(_vecs[0] @ _vecs[1]), 3))
    print("Sim(0, 2):", round(float(_vecs[0] @ _vecs[2]), 3))
    return (client,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Cosine similarity

    **Cosine similarity** measures the angle between two vectors:

    $$\cos(a, b) = \frac{a \cdot b}{\|a\| \, \|b\|}$$

    - `1.0` means identical direction.
    - `0.0` means unrelated (orthogonal).
    - `-1.0` means opposite.

    When vectors are already unit-normalised, cosine similarity reduces to a single dot product (`a @ b`). Still,
    dividing by the norms in your helper makes it safe for any input vector.
    """)
    return


@app.cell
def _(np):
    def cosine_demo(a: np.ndarray, b: np.ndarray) -> float:
        denom = float(np.linalg.norm(a) * np.linalg.norm(b))
        return 0.0 if denom == 0.0 else float(np.dot(a, b) / denom)

    print("Same direction:", cosine_demo(np.array([2.0, 0.0]), np.array([5.0, 0.0])))
    print("Orthogonal:", cosine_demo(np.array([1.0, 0.0]), np.array([0.0, 1.0])))
    print("Zero vector:", cosine_demo(np.array([0.0, 0.0]), np.array([1.0, 0.0])))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Chunking long documents

    Product manuals, policies, and support articles are often longer than a single embedding window. **Chunking**
    splits a long document into fixed-size pieces with a small **overlap** so a sentence straddling a boundary is not
    cut in half.
    """)
    return


@app.cell
def _():
    def chunk_demo(text: str, size: int, overlap: int = 0) -> list[str]:
        step = size - overlap
        return [text[i : i + size] for i in range(0, len(text), step) if text[i : i + size]]

    _policy = "Harbor Goods accepts returns within 45 days of delivery for unused items in original packaging."
    for _idx, _chunk in enumerate(chunk_demo(_policy, size=35, overlap=10)):
        print(f"Chunk {_idx}: {_chunk!r}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · A tiny vector index over Harbor products

    Let's build an in-memory vector index over the Harbor product catalog. Each product becomes a short description
    string, we embed all of them once into a matrix `(N, 256)`, and then any query is a single matrix-vector multiply.
    """)
    return


@app.cell
def _(client, data):
    products = data.load("products")
    product_docs = [
        f"{r.product_name} ({r.brand}) — {r.category} / {r.subcategory}, ${r.list_price:.2f}"
        for r in products.itertuples()
    ]
    product_matrix = client.embed(product_docs)
    print(f"Indexed {len(product_docs)} products -> matrix {product_matrix.shape}")
    return product_docs, product_matrix


@app.cell
def _(mo):
    query_input = mo.ui.text(
        value="rain jacket outerwear",
        label="Search Harbor products:",
    )
    top_k_slider = mo.ui.slider(1, 5, value=3, label="Top k results")
    mo.hstack([query_input, top_k_slider])
    return query_input, top_k_slider


@app.cell
def _(client, mo, np, product_docs, product_matrix, query_input, top_k_slider):
    _qvec = client.embed([query_input.value])[0]
    _scores = product_matrix @ _qvec
    _idxs = np.argsort(-_scores)[: top_k_slider.value].tolist()
    _lines = [
        f"{rank}. ({_scores[i]:.3f}) {product_docs[i]}" for rank, i in enumerate(_idxs, start=1)
    ]
    mo.md("### Top matches\n\n" + "\n".join(_lines))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Assembling RAG context and answering

    Once we have the top-k indices, we pack those documents into a **context block** with a character budget
    (`max_chars`) so we never blow past the model's context limit, and ask the chat model to answer using only that
    context.
    """)
    return


@app.cell
def _(client, np, product_docs, product_matrix):
    _question = "Summarise our outdoor grill options"
    _qvec = client.embed([_question])[0]
    _top = np.argsort(-(product_matrix @ _qvec))[:3].tolist()
    _context = "\n\n".join(product_docs[i] for i in _top)
    _res = client.chat(
        [
            {"role": "system", "content": "Answer using only the provided catalog context."},
            {"role": "user", "content": f"Context:\n{_context}\n\nQuestion: {_question}"},
        ]
    )
    print("Retrieved context:\n", _context)
    print("\nModel answer:\n", _res.content)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · Evaluating retrieval with hit@k

    Before tuning prompts, measure whether the retriever actually finds the right document. **hit@k** is the fraction
    of test queries where the expected document appears in the top `k` retrieved results.
    """)
    return


@app.cell
def _(client, np, product_docs, product_matrix):
    _eval_cases = [
        ("rain jacket", "Rain Jacket"),
        ("trail smoker grill", "Smoker"),
        ("kitchen tongs", "Tongs"),
        ("bath towel set", "Towel"),
    ]
    _hits = 0
    for _q, _expected in _eval_cases:
        _qvec = client.embed([_q])[0]
        _top3 = [product_docs[i] for i in np.argsort(-(product_matrix @ _qvec))[:3]]
        _found = any(_expected.lower() in d.lower() for d in _top3)
        _hits += int(_found)
        print(f"Query={_q!r:22} hit@3={_found}")
    print(f"Overall hit@3: {_hits / len(_eval_cases):.0%}")
    return


@app.cell
def _(L):
    q_rag = L.quiz(
        "Your RAG system gives wrong answers even though the prompt is clear. What should you check first?",
        [
            "Increase temperature to 1.0",
            "Check whether the retriever actually returned the relevant documents (hit@k)",
            "Double the embedding dimension",
            "Remove the system prompt",
        ],
        answer="Check whether the retriever actually returned the relevant documents (hit@k)",
        why="If the right context is not retrieved, the chat model cannot answer accurately. Always measure retrieval quality first.",
    )
    q_rag.ui
    return (q_rag,)


@app.cell
def _(q_rag):
    q_rag.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Dividing by zero in cosine similarity when a query has no known words",
                "Check if either norm is 0 and return 0.0 instead of NaN.",
            ),
            (
                "Setting overlap >= size in chunk_text",
                "Validate overlap < size so the loop always advances and never loops forever.",
            ),
            (
                "Ignoring context length when joining retrieved chunks",
                "Enforce a max_chars or token budget before sending context to the LLM.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("104.08")
    return


if __name__ == "__main__":
    app.run()
