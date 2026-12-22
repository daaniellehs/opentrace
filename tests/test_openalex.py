"""Test the OpenAlex integration using simulated API responses."""

from unittest.mock import call, patch

import httpx
import pytest

from app.integrations.openalex import (
    DOIMismatchError,
    ProviderError,
    PublicationNotFoundError,
    fetch_publication
)

# Define a sample DOI and corresponding OpenAlex metadata.
DOI = "10.1016/j.chbr.2024.100410"

SAMPLE_METADATA = {
    "doi": f"https://doi.org/{DOI}",
    "title": "Sweeter than honey",
    "publication_year": 2024,
    "type": "article",
    "authorships": [
        {
            "author": {
                "display_name": "Danielle Stibbe",
                "orcid": "https://orcid.org/0000-0002-7834-495X"
            }
        }
    ],
    "primary_location": {
        "source": {
            "display_name": "Computers in Human Behavior Reports"
        }
    },
    "abstract_inverted_index": {
        "This": [0],
        "study": [1],
        "investigates": [2],
        "rewards.": [3]
    }
}


@pytest.mark.anyio
async def test_fetch_publication():
    """Verify successful retrieval and parsing of publication metadata."""

    # Construct a simulated OpenAlex response.
    response = httpx.Response(
        status_code=200,
        json=SAMPLE_METADATA,
        request=httpx.Request("GET", "https://api.openalex.org/")
    )

    # Replace the external HTTP request with the simulated response.
    with patch.object(httpx.AsyncClient, "get", return_value=response):
        publication = await fetch_publication(DOI)

    # Verify the standardized publication metadata.
    assert publication.doi == DOI
    assert publication.title == "Sweeter than honey"
    assert publication.year == 2024
    assert publication.publication_type == "article"
    assert publication.source == "OpenAlex"

    # Verify author extraction.
    assert len(publication.authors) == 1
    assert publication.authors[0].name == "Danielle Stibbe"
    assert publication.authors[0].orcid == (
        "https://orcid.org/0000-0002-7834-495X"
    )

    # Verify publication outlet and abstract reconstruction.
    assert publication.publication_outlet == (
        "Computers in Human Behavior Reports"
    )
    assert publication.abstract == "This study investigates rewards."

# Simulate HTTP failures and invalid publication metadata.
@pytest.mark.anyio
@pytest.mark.parametrize(
    "status_code, metadata, expected_error",
    [
        (404, {}, PublicationNotFoundError),
        (503, {}, ProviderError),
        (200, {"title": "Missing DOI"}, ProviderError),
        (200, {"doi": "10.1234/different"}, DOIMismatchError),
    ]
)
async def test_fetch_publication_errors(
    status_code,
    metadata,
    expected_error
):
    """Verify that retrieval failures raise the expected exceptions."""

    # Construct a simulated OpenAlex response.
    response = httpx.Response(
        status_code=status_code,
        json=metadata,
        request=httpx.Request("GET", "https://api.openalex.org/")
    )

    # Simulate retrieval failures without actual waiting.
    with (
        patch.object(httpx.AsyncClient, "get", return_value=response),
        patch("app.integrations.openalex.asyncio.sleep")
    ):
        with pytest.raises(expected_error):
            await fetch_publication(DOI)


@pytest.mark.anyio
async def test_retry_until_success():
    """Verify that retrieval succeeds after temporary failures."""

    # Simulate two temporary failures followed by success.
    request = httpx.Request("GET", "https://api.openalex.org/")

    failure = httpx.Response(503, request=request)
    success = httpx.Response(200, json=SAMPLE_METADATA, request=request)

    # Simulate consecutive responses and bypass actual waiting.
    with (
        patch.object(
            httpx.AsyncClient,
            "get",
            side_effect=[failure, failure, success]
        ) as mock_get,
        patch("app.integrations.openalex.asyncio.sleep") as mock_sleep
    ):
        publication = await fetch_publication(DOI)

    # Verify successful retrieval and exponential backoff.
    assert publication.doi == DOI
    assert mock_get.await_count == 3
    assert mock_sleep.await_args_list == [call(1), call(2)]


@pytest.mark.anyio
async def test_maximum_retry_attempts():
    """Verify that retrieval stops after three failed attempts."""

    response = httpx.Response(
        503,
        request=httpx.Request("GET", "https://api.openalex.org/")
    )

    # Simulate persistent service unavailability.
    with (
        patch.object(httpx.AsyncClient, "get", return_value=response) as mock_get,
        patch("app.integrations.openalex.asyncio.sleep") as mock_sleep
    ):
        with pytest.raises(ProviderError):
            await fetch_publication(DOI)

    assert mock_get.await_count == 3
    assert mock_sleep.await_count == 2


@pytest.mark.anyio
@pytest.mark.parametrize("status_code", [403, 404, 429])
async def test_no_retry_for_non_retryable_responses(status_code):
    """Verify that non-retryable responses stop retrieval immediately."""

    response = httpx.Response(
        status_code,
        request=httpx.Request("GET", "https://api.openalex.org/")
    )

    # Simulate a response that should not trigger another request.
    with (
        patch.object(httpx.AsyncClient, "get", return_value=response) as mock_get,
        patch("app.integrations.openalex.asyncio.sleep") as mock_sleep
    ):
        with pytest.raises((PublicationNotFoundError, ProviderError)):
            await fetch_publication(DOI)

    assert mock_get.await_count == 1
    mock_sleep.assert_not_awaited()


@pytest.mark.anyio
async def test_retry_after_timeout():
    """Verify that a connection timeout triggers another attempt."""

    success = httpx.Response(
        200,
        json=SAMPLE_METADATA,
        request=httpx.Request("GET", "https://api.openalex.org/")
    )

    # Simulate a timeout followed by successful retrieval.
    with (
        patch.object(
            httpx.AsyncClient,
            "get",
            side_effect=[httpx.ReadTimeout("Timeout"), success]
        ) as mock_get,
        patch("app.integrations.openalex.asyncio.sleep") as mock_sleep
    ):
        publication = await fetch_publication(DOI)

    assert publication.doi == DOI
    assert mock_get.await_count == 2
    mock_sleep.assert_awaited_once_with(1)