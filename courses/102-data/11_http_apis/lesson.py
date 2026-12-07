import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import os
    import time

    import httpx
    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, data, httpx, mo, os, time


@app.cell
def _(L):
    L.header("102.11")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## How HTTP APIs work

    Most modern services expose data over **HTTP** (Hypertext Transfer Protocol) as **JSON**:

    - **Method** tells the server what you want: `GET` (read), `POST` (create), `PUT`/`PATCH` (update), `DELETE`.
    - **URL + query parameters** identify the resource: `/products?category=Outdoor&page=1`.
    - **Headers** carry metadata such as `Accept: application/json` and `Authorization: Bearer <token>`.
    - **Status code** tells you what happened: `2xx` = success, `4xx` = client error (`404` Not Found, `429` Too Many Requests), `5xx` = server error.

    To keep this lesson 100% offline and deterministic, we build a fake **Harbor Supplier API** backed by
    `httpx.MockTransport` — the exact same technique you should use in unit tests.
    """)
    return


@app.cell
def _(data, httpx):
    _products_df = data.load("products")
    catalog_items = _products_df[["product_id", "product_name", "category", "list_price"]].to_dict(
        orient="records"
    )
    _by_id = {row["product_id"]: row for row in catalog_items}
    _flaky_calls = {"count": 0}

    def supplier_handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == "/products":
            cat = request.url.params.get("category")
            rows = [r for r in catalog_items if not cat or r["category"] == cat]
            page = int(request.url.params.get("page", "1"))
            page_size = int(request.url.params.get("page_size", "10"))
            start = (page - 1) * page_size
            chunk = rows[start : start + page_size]
            has_more = start + page_size < len(rows)
            next_url = f"/products?page={page + 1}&page_size={page_size}" if has_more else None
            if has_more and cat:
                next_url += f"&category={cat}"
            return httpx.Response(200, json={"items": chunk, "page": page, "next_page": next_url})

        if path.startswith("/products/"):
            pid = path.split("/")[-1]
            if pid in _by_id:
                return httpx.Response(200, json=_by_id[pid])
            return httpx.Response(404, json={"error": f"Unknown product {pid}"})

        if path == "/flaky":
            _flaky_calls["count"] += 1
            if _flaky_calls["count"] < 3:
                return httpx.Response(503, json={"error": "Temporary overload"})
            return httpx.Response(200, json={"status": "ok", "attempt": _flaky_calls["count"]})

        return httpx.Response(404, json={"error": "Not found"})

    transport = httpx.MockTransport(supplier_handler)
    client = httpx.Client(
        base_url="https://supplier.harborgoods.test", transport=transport, timeout=5.0
    )
    print(f"Mock Harbor Supplier API ready with {len(catalog_items)} products.")
    return catalog_items, client


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Making requests with `httpx.Client`

    Always reuse an `httpx.Client` (ideally with a `timeout=...`) instead of calling `httpx.get(...)` in a loop.
    Pass query parameters via `params={...}` so `httpx` encodes them safely, and call `resp.raise_for_status()`
    so HTTP errors do not slip past silently.
    """)
    return


@app.cell
def _(client, httpx):
    _resp = client.get("/products", params={"category": "Outdoor", "page": 1, "page_size": 3})
    _resp.raise_for_status()
    _payload = _resp.json()
    print("Status:", _resp.status_code, "| Items returned:", len(_payload["items"]))
    for _item in _payload["items"]:
        print(f"  {_item['product_id']}: {_item['product_name']} (${_item['list_price']:.2f})")

    try:
        _missing = client.get("/products/P9999")
        _missing.raise_for_status()
    except httpx.HTTPStatusError as _exc:
        print("Handled expected error:", _exc.response.status_code, _exc.response.json())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Pagination

    APIs rarely return all rows in one response. Instead, they return a page of `items` plus a link or
    cursor (`next_page`). Loop until `next_page` is `None`.
    """)
    return


@app.cell
def _(client):
    _all_items = []
    _url = "/products?page=1&page_size=12"
    _pages = 0
    while _url:
        _r = client.get(_url)
        _r.raise_for_status()
        _data = _r.json()
        _all_items.extend(_data["items"])
        _url = _data.get("next_page")
        _pages += 1
    print(f"Fetched {len(_all_items)} products across {_pages} pages.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Retries, rate limits, and timeouts

    Networks hiccup and APIs throttle traffic with **429 Too Many Requests** or **503 Service Unavailable**.
    Good clients:
    1. Always set a `timeout` (e.g. `timeout=5.0` seconds) so a hung server never freezes your script.
    2. Retry transient errors (`429`, `5xx`) with **exponential backoff** (wait a little longer each try).
    3. Never retry permanent client errors like `400`, `401`, or `404`.
    """)
    return


@app.cell
def _(client, time):
    _backoff = 0.01  # short delay for the demo
    for _attempt in range(1, 5):
        _r = client.get("/flaky")
        if _r.status_code in {429, 500, 502, 503, 504} and _attempt < 4:
            print(f"Attempt {_attempt} got {_r.status_code} — retrying...")
            time.sleep(_backoff)
            _backoff *= 2
            continue
        _r.raise_for_status()
        print(f"Attempt {_attempt} succeeded:", _r.json())
        break
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Auth via environment variables and simple caching

    **Never hardcode API keys in source files.** Read them from environment variables with `os.environ.get(...)`.
    When the same endpoint is queried repeatedly, cache responses in memory (or on disk) so you respect
    rate limits and save latency.
    """)
    return


@app.cell
def _(client, os):
    _token = os.environ.get("HARBOR_SUPPLIER_TOKEN")
    _headers = {"Accept": "application/json", "User-Agent": "harbor-goods-client/1.0"}
    if _token:
        _headers["Authorization"] = f"Bearer {_token}"
    print(
        "Headers (token masked):",
        {k: ("***" if k == "Authorization" else v) for k, v in _headers.items()},
    )

    _cache: dict[str, dict] = {}

    def fetch_cached(pid: str) -> dict:
        if pid not in _cache:
            _r = client.get(f"/products/{pid}", headers=_headers)
            _r.raise_for_status()
            _cache[pid] = _r.json()
        return _cache[pid]

    _first = fetch_cached("P00001")
    _second = fetch_cached("P00001")
    print("Cached product:", _first["product_name"], "| Same object:", _first is _second)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Interactive · Query the mock supplier API by category
    """)
    return


@app.cell
def _(catalog_items, mo):
    _cats = sorted({r["category"] for r in catalog_items})
    cat_picker = mo.ui.dropdown(options=_cats, value=_cats[0], label="Category")
    cat_picker
    return (cat_picker,)


@app.cell
def _(cat_picker, client):
    _resp = client.get(
        "/products", params={"category": cat_picker.value, "page": 1, "page_size": 5}
    )
    _resp.raise_for_status()
    _resp.json()["items"]
    return


@app.cell
def _(L):
    q = L.quiz(
        "Which HTTP status codes should your client retry with backoff?",
        [
            "429 (Too Many Requests) and 5xx (Server Errors)",
            "404 (Not Found) and 401 (Unauthorized)",
            "Every non-200 status code forever",
        ],
        answer="429 (Too Many Requests) and 5xx (Server Errors)",
        why="429 and 5xx are transient. 401/404 are client/resource errors that will not fix themselves on retry.",
    )
    q.ui
    return (q,)


@app.cell
def _(q):
    q.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Calling `httpx.get(...)` with no timeout",
                "always pass `timeout=10.0` (or set it on `httpx.Client`) so requests cannot hang forever",
            ),
            (
                "Hardcoding API keys in notebooks or scripts",
                "read secrets from environment variables (`os.environ.get('API_KEY')`)",
            ),
            (
                "Ignoring `resp.status_code` and calling `resp.json()` blindly",
                "call `resp.raise_for_status()` or check `resp.status_code` explicitly first",
            ),
            (
                "Hitting live APIs inside unit tests",
                "inject `httpx.MockTransport` so tests are fast, offline, and deterministic",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.11")
    return


if __name__ == "__main__":
    app.run()
