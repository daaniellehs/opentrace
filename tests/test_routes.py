from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

ENDPOINT = "/api/publications/validate"


def test_valid_doi_request():
    response = client.post(
        ENDPOINT,
        json={"doi": "https://doi.org/10.7554/eLife.73430"}
    )

    assert response.status_code == 200
    assert response.json() == {"doi": "10.7554/elife.73430"}

def test_invalid_doi_request():
    response = client.post(
        ENDPOINT,
        json={"doi": "invalid"}
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "No valid DOI was entered. Please try again."
    )


def test_missing_doi_field():
    response = client.post(
        ENDPOINT,
        json={}
    )

    assert response.status_code == 422


def test_incorrect_doi_type():
    response = client.post(
        ENDPOINT,
        json={"doi": 12345}
    )

    assert response.status_code == 422