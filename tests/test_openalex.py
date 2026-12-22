"""Test OpenAlex metadata retrieval, evidence extraction, and error handling."""

from unittest.mock import call, patch

import httpx
import pytest

from app.integrations import openalex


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
    },
    "open_access": {
        "is_oa": True,
        "oa_status": "gold",
        "oa_url": "https://example.com/publication.pdf"
    }
}


@pytest.fixture
def mock_sleep():
    """Simulate asynchronous waiting during retry tests."""

    with patch("app.integrations.openalex.asyncio.sleep") as sleep:
        yield sleep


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
        publication = await openalex.fetch_publication(DOI)

    # Verify standardized bibliographic metadata.
    metadata = publication.metadata

    assert metadata.doi == DOI
    assert metadata.title == "Sweeter than honey"
    assert metadata.year == 2024
    assert metadata.publication_type == "article"
    assert metadata.source == "OpenAlex"

    # Verify author extraction.
    assert len(metadata.authors) == 1
    assert metadata.authors[0].name == "Danielle Stibbe"
    assert metadata.authors[0].orcid == (
        "https://orcid.org/0000-0002-7834-495X"
    )

    # Verify publication outlet and abstract reconstruction.
    assert metadata.publication_outlet == (
        "Computers in Human Behavior Reports"
    )
    assert metadata.abstract == "This study investigates rewards."

    # Verify nested open access evidence.
    open_access = publication.evidence.open_access

    assert open_access is not None
    assert open_access.is_open is True
    assert open_access.category == "gold"
    assert open_access.url == "https://example.com/publication.pdf"
    assert open_access.source == "OpenAlex"


# Test open, closed, missing, and incomplete open access information.
@pytest.mark.parametrize(
    "metadata, expected_open, expected_category, expected_url",
    [
        (
            {
                "open_access": {
                    "is_oa": True,
                    "oa_status": "gold",
                    "oa_url": "https://example.com/publication.pdf"
                }
            },
            True,
            "gold",
            "https://example.com/publication.pdf"
        ),
        (
            {
                "open_access": {
                    "is_oa": False,
                    "oa_status": "closed",
                    "oa_url": None
                }
            },
            False,
            "closed",
            None
        ),
        (
            {},
            None,
            None,
            None
        ),
        (
            {"open_access": None},
            None,
            None,
            None
        ),
        (
            {"open_access": {"is_oa": True}},
            True,
            None,
            None
        ),
    ]
)
def test_parse_open_access(
    metadata,
    expected_open,
    expected_category,
    expected_url
):
    """Verify that open access evidence preserves available information."""

    evidence = openalex.parse_open_access(metadata)

    assert evidence.is_open is expected_open
    assert evidence.category == expected_category
    assert evidence.url == expected_url
    assert evidence.source == "OpenAlex"


# Simulate HTTP failures and invalid publication metadata.
@pytest.mark.anyio
@pytest.mark.parametrize(
    "status_code, metadata, expected_error",
    [
        (404, {}, openalex.PublicationNotFoundError),
        (503, {}, openalex.ProviderError),
        (200, {"title": "Missing DOI"}, openalex.ProviderError),
        (200, {"doi": "10.1234/different"}, openalex.DOIMismatchError),
    ]
)
async def test_fetch_publication_errors(
    status_code,
    metadata,
    expected_error,
    mock_sleep
):
    """Verify that retrieval failures raise the expected exceptions."""

    # Construct a simulated OpenAlex response.
    response = httpx.Response(
        status_code=status_code,
        json=metadata,
        request=httpx.Request("GET", "https://api.openalex.org/")
    )

    # Verify the expected exception.
    with patch.object(httpx.AsyncClient, "get", return_value=response):
        with pytest.raises(expected_error):
            await openalex.fetch_publication(DOI)


@pytest.mark.anyio
async def test_retry_until_success(mock_sleep):
    """Verify that retrieval succeeds after temporary failures."""

    # Simulate two temporary failures followed by success.
    request = httpx.Request("GET", "https://api.openalex.org/")

    failure = httpx.Response(503, request=request)
    success = httpx.Response(200, json=SAMPLE_METADATA, request=request)

    with patch.object(
        httpx.AsyncClient,
        "get",
        side_effect=[failure, failure, success]
    ) as mock_get:
        publication = await openalex.fetch_publication(DOI)

    # Verify successful retrieval and exponential backoff.
    assert publication.metadata.doi == DOI
    assert mock_get.await_count == 3
    assert mock_sleep.await_args_list == [call(1), call(2)]


@pytest.mark.anyio
async def test_maximum_retry_attempts(mock_sleep):
    """Verify that retrieval stops after three failed attempts."""

    response = httpx.Response(
        503,
        request=httpx.Request("GET", "https://api.openalex.org/")
    )

    # Simulate persistent service unavailability.
    with patch.object(
        httpx.AsyncClient,
        "get",
        return_value=response
    ) as mock_get:
        with pytest.raises(openalex.ProviderError):
            await openalex.fetch_publication(DOI)

    assert mock_get.await_count == 3
    assert mock_sleep.await_count == 2


# Verify that permanent failures and rate limits prevent retries.
@pytest.mark.anyio
@pytest.mark.parametrize(
    "status_code, expected_error",
    [
        (403, openalex.ProviderError),
        (404, openalex.PublicationNotFoundError),
        (429, openalex.ProviderError),
    ]
)
async def test_no_retry_for_non_retryable_responses(
    status_code,
    expected_error,
    mock_sleep
):
    """Verify that non-retryable responses stop retrieval immediately."""

    response = httpx.Response(
        status_code,
        request=httpx.Request("GET", "https://api.openalex.org/")
    )

    with patch.object(
        httpx.AsyncClient,
        "get",
        return_value=response
    ) as mock_get:
        with pytest.raises(expected_error):
            await openalex.fetch_publication(DOI)

    assert mock_get.await_count == 1
    mock_sleep.assert_not_awaited()


@pytest.mark.anyio
async def test_retry_after_timeout(mock_sleep):
    """Verify that a connection timeout triggers another attempt."""

    success = httpx.Response(
        200,
        json=SAMPLE_METADATA,
        request=httpx.Request("GET", "https://api.openalex.org/")
    )

    # Simulate a timeout followed by successful retrieval.
    with patch.object(
        httpx.AsyncClient,
        "get",
        side_effect=[httpx.ReadTimeout("Timeout"), success]
    ) as mock_get:
        publication = await openalex.fetch_publication(DOI)

    assert publication.metadata.doi == DOI
    assert mock_get.await_count == 2
    mock_sleep.assert_awaited_once_with(1)