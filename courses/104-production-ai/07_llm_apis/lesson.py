import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    from pydantic import BaseModel

    from pyclass import data, llm
    from pyclass import lesson as L

    return BaseModel, L, data, llm, mo, pd


@app.cell
def _(L):
    L.header("104.07")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## What an LLM API actually is

    A **Large Language Model (LLM)** predicts the next piece of text given a conversation. Over HTTP, you do not
    send raw prose — you send a **list of messages** (each with a `role` and `content`), a few settings such as
    `temperature`, and optionally a **schema** describing the JSON you want back.

    ### Honest note on `MockLLM` vs real providers

    In this course, `pyclass.llm.get_client()` returns **`MockLLM`** by default. `MockLLM` is a small, deterministic,
    offline Python class — it is **not** a neural network. It exists so every lesson and grader runs fast, free, and
    reproducibly without API keys or network access, while teaching the exact same **plumbing** you use in production.

    When you want to try a real OpenAI-compatible provider (OpenAI, Azure OpenAI, Ollama, LiteLLM, or a corporate
    gateway), set three environment variables in your shell — **never** paste keys into code:

    ```powershell
    $env:PYCLASS_LLM_BASE_URL = "https://api.openai.com/v1"
    $env:PYCLASS_LLM_API_KEY  = "..."   # your own key, never committed
    $env:PYCLASS_LLM_MODEL    = "gpt-4o-mini"
    ```

    With those three variables set, `get_client()` switches to `OpenAICompatibleLLM` (using `httpx`), exposing the
    exact same `.chat(...)` and `.embed(...)` methods.
    """)
    return


@app.cell
def _(llm):
    client = llm.get_client()
    print(f"Active client: {type(client).__name__} (model={client.name})")
    return (client,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Chat messages: `system`, `user`, `assistant`

    Chat APIs take a list of dictionaries. Three roles cover almost every call:

    | Role | Purpose |
    |---|---|
    | `system` | Sets the rules, persona, and output format once at the top. |
    | `user` | The current request or data to process. |
    | `assistant` | Previous model replies (for multi-turn conversations or few-shot examples). |
    """)
    return


@app.cell
def _(client):
    _messages = [
        {"role": "system", "content": "You are a concise Harbor Goods analyst."},
        {"role": "user", "content": "Hello! Ready to review Q4 sales?"},
    ]
    _result = client.chat(_messages, temperature=0.0)
    print("Reply:", _result.content)
    print(f"Tokens — prompt: {_result.prompt_tokens}, completion: {_result.completion_tokens}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Temperature, tokens, and cost

    - **`temperature`** (0.0 to ~2.0) controls randomness. Use `0.0` for analytics, extraction, and classification so
      results are as repeatable as possible. Higher values add variety for brainstorming.
    - **Tokens** are sub-word chunks (~4 characters of English text per token). APIs bill separately for **prompt
      tokens** (input) and **completion tokens** (output).
    - Always estimate prompt size before sending a whole DataFrame! A 10,000-row table can blow past the context
      window and cost dollars per call. Aggregate in Python first, then send the small summary.
    """)
    return


@app.cell
def _(mo):
    prompt_chars = mo.ui.slider(40, 4000, step=40, value=400, label="Prompt length (characters)")
    prompt_chars
    return (prompt_chars,)


@app.cell
def _(llm, mo, prompt_chars):
    _sample = "x" * prompt_chars.value
    _est = llm.estimate_tokens(_sample)
    # Illustrative budget rate: $0.15 per 1M input tokens
    _cost_1000_calls = (_est * 1000 / 1_000_000) * 0.15
    mo.md(
        f"`{prompt_chars.value}` chars ≈ **{_est} tokens**. "
        f"At $0.15 / 1M input tokens, 1,000 calls cost about **${_cost_1000_calls:.4f}**."
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Structured output with Pydantic

    Parsing free-form text with regex is brittle. Modern LLM APIs support **structured outputs**: you pass a
    Pydantic `BaseModel`, the API constrains the reply to match its JSON Schema, and you get back a validated
    Python object.

    `client.chat(..., response_model=MyModel)` returns a `ChatResult` whose `.parsed` attribute is an instance
    of `MyModel`.
    """)
    return


@app.cell
def _(BaseModel, client):
    class SalesDigest(BaseModel):
        region: str
        orders: int
        net_sales: float
        needs_review: bool

    _text = "region: Northeast\norders: 84\nnet_sales: 12450.50\nneeds_review: true"
    _res = client.chat(
        [
            {"role": "system", "content": "Extract the sales digest fields."},
            {"role": "user", "content": _text},
        ],
        response_model=SalesDigest,
    )
    print("Raw JSON:", _res.content)
    print("Parsed:  ", repr(_res.parsed))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Prompt design & safety (no secrets, no PII)

    Good production prompts follow three rules:

    1. **Compute in Python, narrate in the LLM.** LLMs are bad at arithmetic on raw tables. Compute totals,
       counts, and averages with pandas first, then hand the LLM the clean numbers.
    2. **Never send secrets or PII.** Strip customer names, emails, phone numbers, and API keys before building
       the prompt. Send aggregated metrics or anonymised IDs.
    3. **Specify length and tone.** Ask for a concrete format (e.g., *"2 sentences, plain English, cite the numbers"*).
    """)
    return


@app.cell
def _(client, data):
    orders = data.load("orders")
    _done = orders[orders["status"] == "completed"]
    _prompt = (
        f"Summarise Harbor Goods performance in 2 sentences: "
        f"{len(_done)} completed orders, "
        f"${_done['net_sales'].sum():,.2f} net sales, "
        f"${_done['net_sales'].mean():,.2f} average order."
    )
    print("Prompt:", _prompt)
    _reply = client.chat(
        [
            {"role": "system", "content": "You are a retail analyst. Be brief and factual."},
            {"role": "user", "content": _prompt},
        ]
    )
    print("Model: ", _reply.content)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · The evaluation mindset

    Prompting is not "write once and pray." Treat prompts like code:

    - Keep a small set of **test inputs** with expected properties (e.g., valid Pydantic schema, numbers preserved,
      no PII leaked).
    - Run those checks automatically whenever you change a prompt or swap models.
    - Log prompts, token counts, and latency so you can spot regressions early (we will do this with MLflow in
      lesson 104.10).
    """)
    return


@app.cell
def _(L):
    q_safety = L.quiz(
        "You need an LLM to summarise last month's Harbor Goods sales. What should you send in the prompt?",
        [
            "The full customers and orders CSVs so the model can see everything",
            "Aggregated KPIs computed in pandas (order count, net sales, average order) with no customer PII",
            "Your database password so the model can query Postgres directly",
        ],
        answer="Aggregated KPIs computed in pandas (order count, net sales, average order) with no customer PII",
        why="Python/pandas is exact for arithmetic, keeps token costs tiny, and prevents leaking customer PII.",
    )
    q_safety.ui
    return (q_safety,)


@app.cell
def _(q_safety):
    q_safety.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Hardcoding API keys in Python files or notebooks",
                "Read keys from environment variables (PYCLASS_LLM_API_KEY) and keep .env out of git.",
            ),
            (
                "Sending raw customer tables to an LLM for arithmetic",
                "Aggregate in pandas first; send only the small, anonymised summary numbers.",
            ),
            (
                "Parsing free-form LLM text with fragile string splits",
                "Pass a Pydantic BaseModel via response_model and validate the structured JSON.",
            ),
            (
                "Leaving temperature high for data extraction",
                "Use temperature=0.0 for deterministic, repeatable structured outputs.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("104.07")
    return


if __name__ == "__main__":
    app.run()
