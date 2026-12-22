"""Test the availability and responsiveness of the OpenTrace API."""

from fastapi.testclient import TestClient

from app.main import app


# Create a test client without starting a live server.
client = TestClient(app)


def test_health_check():
    """Verify that the health endpoint returns the expected response."""

    response = client.get("/health")

    # Verify the HTTP status code and response content.
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}