import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import asyncio
    import time

    import httpx
    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, asyncio, data, httpx, mo, time


@app.cell
def _(L):
    L.header("102.12")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Concurrency vs parallelism

    When your code fetches 20 web pages or queries 10 microservices, almost all of the clock time is spent
    **waiting** for the network. Two ideas help you stop wasting that time:

    - **Concurrency** means juggling multiple tasks on **one** CPU core: while task A waits on I/O, task B runs.
    - **Parallelism** means running tasks at the exact same instant across **multiple** CPU cores.

    Python's `asyncio` gives you **cooperative concurrency** on a single thread using an **event loop** — a
    scheduler that switches between tasks whenever one hits an `await`.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · `async def`, `await`, and the event loop

    An `async def` function returns a **coroutine** object instead of running right away. You run it by
    passing it to `await` (inside another `async` function or a marimo cell) or `asyncio.run(...)` in a script.

    In marimo, cells can use top-level `await` directly because marimo already runs an event loop.
    """)
    return


@app.cell
async def _(asyncio):
    async def check_stock(sku: str, delay: float = 0.02) -> str:
        await asyncio.sleep(delay)
        return f"{sku}: in stock"

    _single = await check_stock("HG-100")
    print(_single)
    return (check_stock,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Sequential vs concurrent timing

    Compare awaiting five slow calls one by one against running them together with `asyncio.gather`.
    """)
    return


@app.cell
async def _(asyncio, check_stock, time):
    _skus = [f"HG-{i}" for i in range(101, 106)]

    _t0 = time.perf_counter()
    _seq = []
    for _s in _skus:
        _seq.append(await check_stock(_s, delay=0.02))
    _seq_ms = (time.perf_counter() - _t0) * 1000

    _t1 = time.perf_counter()
    _conc = await asyncio.gather(*(check_stock(_s, delay=0.02) for _s in _skus))
    _conc_ms = (time.perf_counter() - _t1) * 1000

    print(f"Sequential: {_seq_ms:5.1f} ms ({len(_seq)} items)")
    print(f"Concurrent: {_conc_ms:5.1f} ms ({len(_conc)} items)")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · `TaskGroup` (Python 3.11+) and `as_completed`

    - `asyncio.gather(*coros)` returns results in **input order**.
    - `asyncio.TaskGroup()` is the modern structured-concurrency way: if any task fails, the group
      automatically cancels the remaining tasks.
    - `asyncio.as_completed(tasks)` yields tasks in **finish order**, which is handy for streaming progress
      (ported from the legacy `intermediate_asyncio_demo.py`).
    """)
    return


@app.cell
async def _(asyncio):
    async def fetch_delay(sku: str, delay: float) -> tuple[str, float]:
        await asyncio.sleep(delay)
        return sku, delay

    # TaskGroup: structured concurrency
    async with asyncio.TaskGroup() as _tg:
        _tasks = [
            _tg.create_task(fetch_delay("HG-A", 0.03)),
            _tg.create_task(fetch_delay("HG-B", 0.01)),
            _tg.create_task(fetch_delay("HG-C", 0.02)),
        ]
    print("TaskGroup results:", [_t.result() for _t in _tasks])

    # as_completed: process fastest first
    _order = []
    for _fut in asyncio.as_completed(
        [
            fetch_delay("HG-A", 0.03),
            fetch_delay("HG-B", 0.01),
            fetch_delay("HG-C", 0.02),
        ]
    ):
        _sku, _d = await _fut
        _order.append(f"{_sku} ({_d:.2f}s)")
    print("as_completed order:", " -> ".join(_order))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Rate limiting with `asyncio.Semaphore`

    Firing 500 concurrent requests at an API will get you rate-limited or banned. An `asyncio.Semaphore(k)`
    caps how many coroutines can enter the protected block at once.
    """)
    return


@app.cell
def _(mo):
    limit_slider = mo.ui.slider(1, 5, value=2, label="Max concurrent tasks")
    limit_slider
    return (limit_slider,)


@app.cell
async def _(asyncio, limit_slider):
    _sem = asyncio.Semaphore(limit_slider.value)
    _state = {"active": 0, "peak": 0}

    async def _worker(n: int) -> int:
        async with _sem:
            _state["active"] += 1
            _state["peak"] = max(_state["peak"], _state["active"])
            await asyncio.sleep(0.01)
            _state["active"] -= 1
            return n

    _done = await asyncio.gather(*(_worker(i) for i in range(8)))
    print(
        f"Completed {len(_done)} tasks with limit={limit_slider.value}; observed peak={_state['peak']}"
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Bounding waits with `asyncio.timeout`

    Network calls can hang forever. Wrap any `await` in `async with asyncio.timeout(seconds):` (Python 3.11+)
    so your program recovers cleanly when a service is slow.
    """)
    return


@app.cell
async def _(asyncio):
    async def slow_supplier() -> str:
        await asyncio.sleep(0.05)
        return "late response"

    try:
        async with asyncio.timeout(0.01):
            _res = await slow_supplier()
    except TimeoutError:
        _res = "fallback: cached price"
    print("Result:", _res)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · Async HTTP with `httpx.AsyncClient` and `MockTransport`

    `httpx.AsyncClient` lets you fetch multiple endpoints concurrently. Here we simulate a Harbor Goods
    product-lookup API offline using `httpx.MockTransport`.
    """)
    return


@app.cell
async def _(asyncio, data, httpx):
    _products = data.load("products").head(5)
    _catalog = {
        str(row.product_id): {"name": row.product_name, "price": float(row.list_price)}
        for row in _products.itertuples()
    }

    async def _handler(request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(0.01)
        pid = request.url.path.rsplit("/", 1)[-1]
        if pid in _catalog:
            return httpx.Response(200, json=_catalog[pid])
        return httpx.Response(404, json={"error": "not found"})

    _transport = httpx.MockTransport(_handler)
    async with httpx.AsyncClient(
        transport=_transport, base_url="https://api.harbor.test"
    ) as _client:
        _responses = await asyncio.gather(*(_client.get(f"/products/{pid}") for pid in _catalog))

    for _r in _responses:
        print(_r.status_code, _r.json())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 7 · When NOT to use `async`

    `asyncio` speeds up **I/O-bound** work (HTTP calls, database queries, sockets). It does **not** speed up
    **CPU-bound** work (number crunching, image resizing, heavy pandas transforms) because everything still
    runs on one thread — a CPU-heavy function blocks the entire event loop.

    For CPU-bound work, reach for vectorized NumPy/pandas, `concurrent.futures.ProcessPoolExecutor`, or a
    compiled engine like Polars/DuckDB.
    """)
    return


@app.cell
def _(L):
    q_when = L.quiz(
        "Which workload benefits most from `asyncio`?",
        [
            "Fetching inventory from 40 supplier REST APIs",
            "Computing a 10-million-row matrix multiplication in pure Python",
            "Sorting a single in-memory list of 500,000 integers",
        ],
        answer="Fetching inventory from 40 supplier REST APIs",
        why="Async shines when tasks spend most of their time waiting on network or disk I/O.",
    )
    q_when.ui
    return (q_when,)


@app.cell
def _(q_when):
    q_when.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Calling `time.sleep(1)` inside an `async def`",
                "`time.sleep` blocks the entire event loop. Always use `await asyncio.sleep(...)`.",
            ),
            (
                "Forgetting `await` on a coroutine",
                "You get a coroutine object (and a RuntimeWarning) instead of the result. Always `await` or schedule it.",
            ),
            (
                "Spawning unbounded tasks with `gather` on 10,000 URLs",
                "Use `asyncio.Semaphore` to cap concurrency so you don't overwhelm the server or your sockets.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.12")
    return


if __name__ == "__main__":
    app.run()
