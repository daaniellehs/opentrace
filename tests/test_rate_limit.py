"""Test publication search and refresh rate limits."""

from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from app.integrations.openalex import PublicationNotFoundError
from app.main import app
from app.services import rate_limit


client = TestClient(app)

ENDPOINT = "/api/publications/search"
DOI = "10.1234/example"


@pytest.fixture(autouse=True)
def reset_rate_limits(monkeypatch):
    """Isolate request counters and simulate deployment."""

    monkeypatch.setattr(rate_limit, "requests", {})
    monkeypatch.setenv("RAILWAY_ENVIRONMENT_ID", "test")
    monkeypatch.setattr(rate_limit, "monotonic", lambda: 100.0)


@pytest.fixture
def mocked_publication(monkeypatch):
    """Prevent actual external publication requests."""

    mock = AsyncMock(
        side_effect=PublicationNotFoundError()
    )

    monkeypatch.setattr(
        "app.api.routes.get_publication",
        mock
    )

    return mock


def search(refresh=False, ip="192.0.2.1"):
    """Submit a publication request from a simulated client."""

    return client.post(
        ENDPOINT,
        json={"doi": DOI},
        params={"refresh": refresh},
        headers={"X-Real-IP": ip}
    )


def test_search_limit(mocked_publication):
    """Reject the eleventh search within one minute."""

    for _ in range(10):
        assert search().status_code == 404

    response = search()

    assert response.status_code == 429
    assert mocked_publication.await_count == 10


def test_refresh_limit(mocked_publication):
    """Reject the fourth forced refresh."""

    for _ in range(3):
        assert search(refresh=True).status_code == 404

    response = search(refresh=True)

    assert response.status_code == 429
    assert mocked_publication.await_count == 3


def test_refresh_counts_toward_search_limit(mocked_publication):
    """Include refreshes in the overall search limit."""

    for _ in range(3):
        search(refresh=True)

    for _ in range(7):
        search()

    assert search().status_code == 429


def test_independent_clients(mocked_publication):
    """Maintain separate limits for different client addresses."""

    for _ in range(10):
        search(ip="192.0.2.1")

    assert search(ip="192.0.2.1").status_code == 429
    assert search(ip="192.0.2.2").status_code == 404


def test_retry_after_header(mocked_publication):
    """Communicate the remaining waiting time."""

    for _ in range(10):
        search()

    response = search()

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "60"
    assert "Too many requests" in response.json()["detail"]


def test_rate_limit_expiration(mocked_publication, monkeypatch):
    """Allow new requests after the time window expires."""

    for _ in range(10):
        search()

    # Simulate the passage of one minute.
    monkeypatch.setattr(
        rate_limit,
        "monotonic",
        lambda: 160.0
    )

    assert search().status_code == 404


def test_local_ip_header_ignored(mocked_publication, monkeypatch):
    """Ignore proxy headers outside the Railway environment."""

    monkeypatch.delenv("RAILWAY_ENVIRONMENT_ID")

    for _ in range(10):
        search(ip="192.0.2.1")

    assert search(ip="192.0.2.2").status_code == 429