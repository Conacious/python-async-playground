from __future__ import annotations

from typing import Any

import pytest

from async_playground.core.http_client import fetch_all


class DummyResponse:
    def __init__(self, status_code: int, url: str) -> None:
        self.status_code = status_code
        self.url = url

    def raise_for_status(self) -> None:
        # For this test, assume all statuses are OK
        return


@pytest.mark.asyncio
async def test_fetch_all_uses_httpx_client(monkeypatch: Any) -> None:
    urls = ["https://example.com/1", "https://example.com/2"]

    async def fake_get(
        self: Any, url: str
    ) -> DummyResponse:  # `self` is the AsyncClient
        return DummyResponse(status_code=200, url=url)

    # Patch httpx.AsyncClient.get used inside our module
    monkeypatch.setattr(
        "async_playground.core.http_client.httpx.AsyncClient.get",
        fake_get,
    )

    results = await fetch_all(urls, timeout=5.0, max_concurrent=5)

    assert len(results) == len(urls)
    for url, res in zip(urls, results, strict=True):
        assert url in res
        assert "200" in res
