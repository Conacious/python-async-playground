from __future__ import annotations

from fastapi.testclient import TestClient

from async_playground.api import app

client = TestClient(app)


def test_fetch_endpoint_basic() -> None:
    response = client.post(
        "/fetch",
        json={
            "urls": ["https://example.com"],
            "timeout": 5.0,
            "max_concurrent": 2,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 1
