import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import inspect
    import json

    import marimo as mo
    from pydantic import BaseModel, Field

    from pyclass import data, llm
    from pyclass import lesson as L

    return BaseModel, Field, L, data, inspect, json, llm, mo


@app.cell
def _(L):
    L.header("104.09")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why tool calling?

    An LLM cannot query your database or calculate exact monthly sales on its own — it only predicts text.
    **Tool calling** (also called **function calling**) bridges that gap:

    1. You send the model a list of **tool schemas** (name, description, and JSON Schema for parameters).
    2. The model does **not** run your code. It returns a structured `ToolCall(name, arguments)` request.
    3. **Your Python code** validates the call, runs the function, and sends the result back as a `role="tool"` message.
    4. The model reads the tool result and writes the final answer.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders")
    stores = data.load("stores")
    order_items = data.load("order_items")
    products = data.load("products")

    completed = orders[orders["status"] == "completed"].merge(
        stores[["store_id", "region"]], on="store_id"
    )
    completed["month"] = completed["order_date"].astype(str).str.slice(0, 7)
    print("Regions:", sorted(completed["region"].unique().tolist()))
    print("Sample months:", sorted(completed["month"].unique().tolist())[-4:])
    return completed, order_items, products


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Build Harbor sales-assistant tools

    Let's define two plain Python functions over the Harbor data: `get_sales(region, month)` and `top_products(n)`.
    Clear names, docstrings, and type hints are not just good style — they become the schema the LLM reads.
    """)
    return


@app.cell
def _(completed, order_items, products):
    def get_sales(region: str = "West", month: str = "2025-12") -> str:
        """Return total completed sales for a region and YYYY-MM month."""
        sub = completed[
            (completed["region"].str.lower() == region.lower()) & (completed["month"] == month)
        ]
        total = float(sub["net_sales"].sum())
        return f"{region} sales in {month}: ${total:,.2f} across {len(sub)} orders"

    def top_products(n: int = 3) -> str:
        """Return the top n best selling products by net sales."""
        merged = order_items.merge(products[["product_id", "product_name"]], on="product_id")
        top = merged.groupby("product_name")["net_amount"].sum().nlargest(n)
        return ", ".join(f"{name} (${val:,.2f})" for name, val in top.items())

    print(get_sales("West", "2025-12"))
    print(top_products(3))
    return get_sales, top_products


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Tool schemas (from pydantic or `inspect`)

    OpenAI-compatible APIs expect each tool as a dictionary:

    ```python
    {
        "type": "function",
        "function": {
            "name": "...",
            "description": "...",
            "parameters": {"type": "object", "properties": {...}, "required": [...]},
        },
    }
    ```

    You can generate the `parameters` JSON Schema from a pydantic model (`Model.model_json_schema()`) or inspect a
    function's signature directly.
    """)
    return


@app.cell
def _(BaseModel, Field, json):
    class SalesArgs(BaseModel):
        region: str = Field(description="Harbor region name, e.g. West")
        month: str = Field(description="Month in YYYY-MM format")

    print(json.dumps(SalesArgs.model_json_schema(), indent=2))
    return


@app.cell
def _(get_sales, inspect, json, top_products):
    _TYPE_MAP = {str: "string", int: "integer", float: "number", bool: "boolean"}

    def make_schema(func):
        sig = inspect.signature(func)
        props = {}
        required = []
        for pname, param in sig.parameters.items():
            props[pname] = {"type": _TYPE_MAP.get(param.annotation, "string")}
            if param.default is inspect.Parameter.empty:
                required.append(pname)
        return {
            "type": "function",
            "function": {
                "name": func.__name__,
                "description": (inspect.getdoc(func) or "").splitlines()[0]
                if inspect.getdoc(func)
                else "",
                "parameters": {"type": "object", "properties": props, "required": required},
            },
        }

    tool_schemas = [make_schema(get_sales), make_schema(top_products)]
    print(json.dumps(tool_schemas[1], indent=2))
    return make_schema, tool_schemas


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · One tool-calling round trip

    Watch what `MockLLM.chat(messages, tools=...)` returns on turn 1 vs turn 2:

    - **Turn 1**: no `role="tool"` message yet, so the model returns `tool_calls=[ToolCall(...)]`.
    - **Turn 2**: we append the tool result as `{"role": "tool", "content": ...}`, and the model returns the final text.

    This is a **mock-only transcript**. Real OpenAI Chat Completions requires you to append
    the assistant's tool-call message first, then append one tool message per call. Each tool
    message must carry the matching `tool_call_id`. The arguments in the assistant message are
    a JSON-encoded string. Here is the message array sent on the second request (shown only):

    ```json
    [
      {"role": "user", "content": "What are the top 3 selling products?"},
      {"role": "assistant", "content": null, "tool_calls": [
        {"id": "call_123", "type": "function", "function": {
          "name": "top_products", "arguments": "{\"n\":3}"
        }}
      ]},
      {"role": "tool", "tool_call_id": "call_123", "content": "[\"Tea\",\"Coffee\",\"Jam\"]"}
    ]
    ```

    The course adapter exposes tool names and parsed arguments, but not the provider's call
    IDs. Don't swap in a live client for this loop; it cannot construct that transcript.
    """)
    return


@app.cell
def _(get_sales, llm, tool_schemas, top_products):
    client = llm.MockLLM()
    tool_registry = {"get_sales": get_sales, "top_products": top_products}

    _msgs = [{"role": "user", "content": "What are the top 3 selling products?"}]
    _turn1 = client.chat(_msgs, tools=tool_schemas)
    print("Turn 1 tool_calls:", _turn1.tool_calls)

    _call = _turn1.tool_calls[0]
    _output = str(tool_registry[_call.name](**_call.arguments))
    _msgs.append({"role": "tool", "content": _output})
    _turn2 = client.chat(_msgs, tools=tool_schemas)
    print("Turn 2 answer:", _turn2.content)
    return client, tool_registry


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · The agent loop and guardrails

    An **agent** is simply a `for` loop that keeps calling the LLM until it stops requesting tools — or until a
    guardrail triggers:

    - **Allow-list**: only execute functions explicitly registered in `tools` (never `eval` or arbitrary imports).
    - **Max steps**: cap iterations (e.g. `max_steps=4`) so a confused model cannot loop forever and burn budget.
    - **Clear errors**: reject unknown tool names loudly.
    """)
    return


@app.cell
def _(make_schema):
    def run_sales_agent(llm_client, question, tools, max_steps=4):
        schemas = [make_schema(fn) for fn in tools.values()]
        messages = [{"role": "user", "content": question}]
        for _step in range(max_steps):
            res = llm_client.chat(messages, tools=schemas)
            if not res.tool_calls:
                return res.content
            for call in res.tool_calls:
                if call.name not in tools:
                    raise ValueError(f"Tool not allowed: {call.name}")
                result_text = str(tools[call.name](**call.arguments))
                messages.append({"role": "tool", "content": result_text})
        raise RuntimeError(f"Agent exceeded max_steps={max_steps}")

    return (run_sales_agent,)


@app.cell
def _(mo):
    question_picker = mo.ui.dropdown(
        options=[
            "What are the top 3 selling products?",
            "What are the top 5 selling products?",
            "Show sales for region: West in 2025-12",
            "Hello, what can you do?",
        ],
        value="What are the top 3 selling products?",
        label="Ask the Harbor sales assistant",
    )
    question_picker
    return (question_picker,)


@app.cell
def _(client, mo, question_picker, run_sales_agent, tool_registry):
    _reply = run_sales_agent(client, question_picker.value, tool_registry, max_steps=4)
    mo.md(f"**Question:** {question_picker.value}\n\n**Assistant:** {_reply}")
    return


@app.cell
def _(L):
    q_guardrail = L.quiz(
        "Why must an agent loop enforce both an allow-list and a max_steps limit?",
        [
            "To make the model write longer answers",
            "To prevent arbitrary code execution and runaway token spend",
            "Because Python does not support while loops",
        ],
        answer="To prevent arbitrary code execution and runaway token spend",
        why="An allow-list restricts what code can run, and max_steps bounds cost and latency if the model loops.",
    )
    q_guardrail.ui
    return (q_guardrail,)


@app.cell
def _(q_guardrail):
    q_guardrail.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Running `eval()` or `getattr()` on whatever name the LLM returns",
                "Dispatch strictly through an explicit `tools: dict[str, Callable]` allow-list.",
            ),
            (
                "Using `while True:` with no step limit",
                "Always bound the loop with `max_steps` and raise a clear error if exceeded.",
            ),
            (
                "Forgetting to append the `role='tool'` message back to the conversation",
                "Without the tool result in `messages`, the model will keep requesting the same tool.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("104.09")
    return


if __name__ == "__main__":
    app.run()
