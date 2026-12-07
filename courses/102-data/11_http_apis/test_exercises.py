"""Grader for 102.11 (HTTP APIs) — 100% offline using httpx.MockTransport."""

import httpx
import pytest


def _make_client(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler), base_url="https://api.harbor.test")


def test_get_product__found(ex):
    def handler(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/products/P0001":
            return httpx.Response(200, json={"product_id": "P0001", "name": "Camp Stove"})
        return httpx.Response(404, json={"error": "not found"})

    with _make_client(handler) as client:
        got = ex.get_product(client, "P0001")
        assert got == {"product_id": "P0001", "name": "Camp Stove"}


def test_get_product__not_found_returns_none(ex):
    def handler(req: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"error": "not found"})

    with _make_client(handler) as client:
        assert ex.get_product(client, "P9999") is None, "return None on HTTP 404"


def test_get_product__server_error_raises(ex):
    def handler(req: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"error": "boom"})

    with _make_client(handler) as client, pytest.raises(httpx.HTTPStatusError):
        ex.get_product(client, "P0001")


def test_fetch_all_pages(ex):
    pages = {
        "1": {"items": [{"id": 1}, {"id": 2}], "next_page": "/products?page=2"},
        "2": {"items": [{"id": 3}], "next_page": None},
    }

    def handler(req: httpx.Request) -> httpx.Response:
        page = req.url.params.get("page", "1")
        return httpx.Response(200, json=pages[page])

    with _make_client(handler) as client:
        got = ex.fetch_all_pages(client, "/products?page=1")
        assert got == [{"id": 1}, {"id": 2}, {"id": 3}], "collect items from every page"


def test_get_with_retry__succeeds_after_503(ex):
    calls = {"n": 0}

    def handler(req: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] < 3:
            return httpx.Response(503, json={"error": "try again"})
        return httpx.Response(200, json={"ok": True})

    with _make_client(handler) as client:
        resp = ex.get_with_retry(client, "/flaky", attempts=3)
        assert resp.status_code == 200
        assert calls["n"] == 3


def test_get_with_retry__does_not_retry_404(ex):
    calls = {"n": 0}

    def handler(req: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(404, json={"error": "missing"})

    with _make_client(handler) as client:
        with pytest.raises(httpx.HTTPStatusError):
            ex.get_with_retry(client, "/missing", attempts=3)
        assert calls["n"] == 1, "do not retry non-429 4xx responses"


def test_get_with_retry__gives_up_after_attempts(ex):
    calls = {"n": 0}

    def handler(req: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(503, json={"error": "down"})

    with _make_client(handler) as client:
        with pytest.raises(httpx.HTTPStatusError):
            ex.get_with_retry(client, "/down", attempts=3)
        assert calls["n"] == 3, "try exactly `attempts` times, then raise"


def test_get_with_retry__retries_429(ex):
    calls = {"n": 0}

    def handler(req: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(429 if calls["n"] == 1 else 200, json={"ok": calls["n"] > 1})

    with _make_client(handler) as client:
        assert ex.get_with_retry(client, "/limited", attempts=3).status_code == 200
        assert calls["n"] == 2, "429 Too Many Requests is worth retrying"


def test_build_headers__with_and_without_token(ex):
    h1 = ex.build_headers("tok_123")
    assert h1["Accept"] == "application/json"
    assert h1["User-Agent"] == "harbor-goods-client/1.0"
    assert h1["Authorization"] == "Bearer tok_123"

    h2 = ex.build_headers(None)
    assert h2["Accept"] == "application/json"
    assert "Authorization" not in h2, "omit Authorization when token is None"

    h3 = ex.build_headers("")
    assert "Authorization" not in h3, "omit Authorization when token is empty"
