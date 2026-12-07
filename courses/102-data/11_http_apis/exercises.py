"""102.11 · HTTP APIs — exercises.

Work in workspace/102.11/exercises.py, then run `uv run course check 102.11`.
All functions accept an ``httpx.Client`` so tests can inject ``httpx.MockTransport``
without touching the network.
"""

from typing import Any

import httpx


def get_product(client: httpx.Client, pid: str) -> dict[str, Any] | None:
    """Fetch ``/products/{pid}`` and return the parsed JSON dict, or ``None`` on HTTP 404.

    For any other non-2xx status code, raise ``httpx.HTTPStatusError`` via ``raise_for_status()``.

    >>> # get_product(mock_client, 'P0001')['product_id'] == 'P0001'
    """
    raise NotImplementedError


def fetch_all_pages(client: httpx.Client, url: str) -> list[dict[str, Any]]:
    """Follow paginated responses starting at ``url`` and return all items combined.

    Each page returns JSON shaped like ``{"items": [...], "next_page": "/products?page=2" | None}``.
    Keep requesting ``next_page`` until it is ``None`` or empty.
    Raise on HTTP error status codes.

    >>> # len(fetch_all_pages(mock_client, '/products?page=1'))
    """
    raise NotImplementedError


def get_with_retry(client: httpx.Client, url: str, attempts: int = 3) -> httpx.Response:
    """GET ``url`` up to ``attempts`` times, retrying on 5xx or 429 responses.

    Return the first 2xx response immediately. Do NOT retry 4xx errors other than 429 —
    raise ``httpx.HTTPStatusError`` immediately. If all attempts fail, raise the last
    ``httpx.HTTPStatusError``.

    >>> # resp = get_with_retry(flaky_client, '/flaky', attempts=3)
    >>> # resp.status_code == 200
    """
    raise NotImplementedError


def build_headers(token: str | None) -> dict[str, str]:
    """Build standard JSON API request headers.

    Always include ``"Accept": "application/json"`` and ``"User-Agent": "harbor-goods-client/1.0"``.
    If ``token`` is a non-empty string, also include ``"Authorization": f"Bearer {token}"``.

    >>> build_headers('secret')['Authorization']
    'Bearer secret'
    >>> 'Authorization' in build_headers(None)
    False
    """
    raise NotImplementedError
