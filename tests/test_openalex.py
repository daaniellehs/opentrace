"""Test OpenAlex retrieval, classification, and error handling."""

from unittest.mock import call, patch

import httpx
import pytest

from app.integrations import openalex

DOI = "10.1016/j.chbr.2024.100410"
URL = "https://example.com/paper"
PUBLISHED = {"version": "publishedVersion", "is_oa": True, "landing_page_url": URL}

SAMPLE_METADATA = {
    "doi": f"https://doi.org/{DOI}",
    "title": "Sweeter than honey",
    "publication_year": 2024,
    "type": "article",
    "authorships": [
        {
            "author": {
                "display_name": "Danielle Stibbe",
                "orcid": "https://orcid.org/0000-0002-7834-495X",
            }
        }
    ],
    "primary_location": {
        "source": {"display_name": "Computers in Human Behavior Reports"}
    },
    "abstract_inverted_index": {
        "study": [1],
        "This": [0],
        "investigates": [2],
        "rewards.": [3],
    },
    "open_access": {"is_oa": True, "oa_status": "gold", "oa_url": URL},
    "best_oa_location": PUBLISHED,
    "locations": [PUBLISHED],
}


def response(status, data=None):
    """Build an offline HTTP response."""
    return httpx.Response(
        status, json=data or {}, request=httpx.Request("GET", openalex.BASE_URL)
    )


@pytest.fixture
def mock_sleep():
    """Skip real delays between attempts."""
    with patch("app.integrations.http_client.asyncio.sleep") as sleep:
        yield sleep


@pytest.mark.anyio
async def test_fetch_publication():
    """Check the complete nested response."""
    with patch.object(
        httpx.AsyncClient, "get", return_value=response(200, SAMPLE_METADATA)
    ):
        publication = await openalex.fetch_publication(DOI)

    metadata = publication.metadata
    assert metadata.doi == DOI
    assert metadata.title == "Sweeter than honey"
    assert metadata.year == 2024
    assert metadata.publication_type == "article"
    assert metadata.source == "OpenAlex"
    assert len(metadata.authors) == 1
    assert metadata.authors[0].name == "Danielle Stibbe"
    assert metadata.authors[0].orcid == "https://orcid.org/0000-0002-7834-495X"
    assert metadata.publication_outlet == "Computers in Human Behavior Reports"
    assert metadata.abstract == "This study investigates rewards."

    oa = publication.evidence.open_access
    assert oa.is_open is True
    assert oa.category == "gold"
    assert oa.url == URL
    assert oa.source == "OpenAlex"
    assert publication.evidence.preprint.identified is None
    assert publication.evidence.preprint.locations == []


# Verify classification based on reported OpenAlex access status.
@pytest.mark.parametrize(
    "status, expected_open, expected_category",
    [
        ("gold", True, "gold"),
        ("diamond", True, "diamond"),
        ("hybrid", True, "hybrid"),
        ("bronze", True, "bronze"),
        ("green", True, "green"),
        ("closed", False, "closed"),
        (None, None, None),
    ]
)
def test_parse_open_access(status, expected_open, expected_category):
    """Verify that OpenAlex classifications determine open access."""

    metadata = {
        "open_access": {
            "oa_status": status,
            "oa_url": "https://example.com/publication.pdf"
        }
    }

    evidence = openalex.parse_open_access(metadata)

    assert evidence.is_open is expected_open
    assert evidence.category == expected_category
    assert evidence.source == "OpenAlex"

    if expected_open:
        assert evidence.url == "https://example.com/publication.pdf"
    else:
        assert evidence.url is None


@pytest.mark.parametrize(
    "version, accessible, url, expected",
    [
        ("submittedVersion", True, URL, True),
        ("submittedVersion", False, URL, None),
        ("submittedVersion", True, None, None),
        ("acceptedVersion", True, URL, None),
        ("publishedVersion", True, URL, None),
        (None, True, URL, None),
    ],
)
def test_parse_preprint(version, accessible, url, expected):
    """Require a public submitted version with a link."""
    evidence = openalex.parse_preprint(
        {
            "locations": [
                {
                    "version": version,
                    "is_oa": accessible,
                    "landing_page_url": url,
                    "source": {"display_name": "Example Repository"},
                }
            ]
        }
    )
    assert evidence.identified is expected
    assert evidence.source == "OpenAlex"
    if expected:
        assert len(evidence.locations) == 1
        assert evidence.locations[0].url == url
        assert evidence.locations[0].repository == "Example Repository"
    else:
        assert evidence.locations == []


def test_green_access_with_accessible_preprint():
    """Verify that green open access and preprint evidence can coexist."""

    # Simulate the reference publication.
    doi = "10.1177/14773708261450067"
    preprint_url = "https://doi.org/10.31235/osf.io/4xbc9_v1"

    metadata = {
        "doi": doi,
        "open_access": {
            "is_oa": True,
            "oa_status": "green",
            "oa_url": preprint_url
        },
        "locations": [
            {
                "version": "publishedVersion",
                "is_oa": False,
                "landing_page_url": f"https://doi.org/{doi}"
            },
            {
                "version": "submittedVersion",
                "is_oa": True,
                "landing_page_url": preprint_url,
                "source": {
                    "display_name": "SocArXiv (OSF Preprints)"
                }
            },
            {
                "version": "submittedVersion",
                "is_oa": True,
                "landing_page_url": "https://osf.io/4xbc9",
                "source": {
                    "display_name": "SocArXiv (OSF Preprints)"
                }
            }
        ]
    }

    publication = openalex.parse_publication(metadata, doi)

    # Verify the reported open access classification.
    open_access = publication.evidence.open_access

    assert open_access is not None
    assert open_access.is_open is True
    assert open_access.category == "green"
    assert open_access.url == preprint_url

    # Verify independent preprint identification.
    preprint = publication.evidence.preprint

    assert preprint is not None
    assert preprint.identified is True
    assert len(preprint.locations) == 1
    assert preprint.locations[0].repository == "SocArXiv (OSF Preprints)"
    assert preprint.locations[0].url == preprint_url


@pytest.mark.anyio
@pytest.mark.parametrize(
    "status, data, error",
    [
        (404, {}, openalex.PublicationNotFoundError),
        (503, {}, openalex.ProviderError),
        (200, {"title": "Missing DOI"}, openalex.ProviderError),
        (200, {"doi": "10.1234/different"}, openalex.DOIMismatchError),
    ],
)
async def test_fetch_publication_errors(status, data, error, mock_sleep):
    """Translate HTTP failures and invalid metadata into application errors."""
    with (
        patch.object(httpx.AsyncClient, "get", return_value=response(status, data)),
        pytest.raises(error),
    ):
        await openalex.fetch_publication(DOI)


@pytest.mark.anyio
async def test_retry_until_success(mock_sleep):
    """Verify recovery and exponential backoff."""
    results = [response(503), response(503), response(200, SAMPLE_METADATA)]
    with patch.object(httpx.AsyncClient, "get", side_effect=results) as get:
        publication = await openalex.fetch_publication(DOI)
    assert publication.metadata.doi == DOI
    assert get.await_count == 3
    assert mock_sleep.await_args_list == [call(1), call(2)]


@pytest.mark.anyio
async def test_maximum_retry_attempts(mock_sleep):
    """Stop after three failed attempts."""
    with (
        patch.object(httpx.AsyncClient, "get", return_value=response(503)) as get,
        pytest.raises(openalex.ProviderError),
    ):
        await openalex.fetch_publication(DOI)
    assert get.await_count == 3
    assert mock_sleep.await_count == 2


@pytest.mark.anyio
@pytest.mark.parametrize(
    "status, error",
    [
        (403, openalex.ProviderError),
        (404, openalex.PublicationNotFoundError),
        (429, openalex.ProviderError),
    ],
)
async def test_no_retry_for_non_retryable_responses(status, error, mock_sleep):
    """Stop immediately on access restrictions, missing records, or rate limits."""
    with (
        patch.object(httpx.AsyncClient, "get", return_value=response(status)) as get,
        pytest.raises(error),
    ):
        await openalex.fetch_publication(DOI)
    assert get.await_count == 1
    mock_sleep.assert_not_awaited()


@pytest.mark.anyio
async def test_retry_after_timeout(mock_sleep):
    """Retry a timeout once when the next request succeeds."""
    results = [httpx.ReadTimeout("Timeout"), response(200, SAMPLE_METADATA)]
    with patch.object(httpx.AsyncClient, "get", side_effect=results) as get:
        publication = await openalex.fetch_publication(DOI)
    assert publication.metadata.doi == DOI
    assert get.await_count == 2
    mock_sleep.assert_awaited_once_with(1)
