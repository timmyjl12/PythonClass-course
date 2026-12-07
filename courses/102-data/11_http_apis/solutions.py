"""102.11 · HTTP APIs — reference solutions."""

from typing import Any

import httpx


def get_product(client: httpx.Client, pid: str) -> dict[str, Any] | None:
    resp = client.get(f"/products/{pid}")
    if resp.status_code == 404:
        return None
    resp.raise_for_status()
    return resp.json()


def fetch_all_pages(client: httpx.Client, url: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    next_url: str | None = url
    while next_url:
        resp = client.get(next_url)
        resp.raise_for_status()
        payload = resp.json()
        items.extend(payload.get("items", []))
        next_url = payload.get("next_page")
    return items


def get_with_retry(client: httpx.Client, url: str, attempts: int = 3) -> httpx.Response:
    last_resp: httpx.Response | None = None
    for _ in range(attempts):
        resp = client.get(url)
        if resp.is_success:
            return resp
        last_resp = resp
        # Only retry rate limits (429) and server errors (5xx)
        if resp.status_code != 429 and resp.status_code < 500:
            resp.raise_for_status()
    assert last_resp is not None
    last_resp.raise_for_status()
    return last_resp


def build_headers(token: str | None) -> dict[str, str]:
    headers = {
        "Accept": "application/json",
        "User-Agent": "harbor-goods-client/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers
