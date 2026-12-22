"""Retrieve publication metadata and open science evidence from OpenAlex."""

import asyncio
import os
from urllib.parse import quote

import httpx
from pydantic import ValidationError

from app.schemas import publication as schemas
from app.services.doi import normalize_doi

BASE_URL = "https://api.openalex.org/works/"
MAX_ATTEMPTS = 3
REQUEST_TIMEOUT = 10
RETRYABLE_STATUS_CODES = {500, 502, 503, 504}


class PublicationNotFoundError(Exception):
    """The publication could not be found."""


class ProviderError(Exception):
    """The provider could not deliver usable information."""


class DOIMismatchError(Exception):
    """The returned DOI differs from the requested DOI."""


def reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str | None:
    """Restore the original word order from an inverted index."""

    if not inverted_index:
        return None

    words = []
    for word, positions in inverted_index.items():
        for position in positions:
            words.append((position, word))

    words.sort()
    return " ".join(word for _, word in words) or None


def location_url(location: dict) -> str | None:
    """Prefer a landing page and fall back to a PDF."""
    return location.get("landing_page_url") or location.get("pdf_url")


def parse_open_access(metadata: dict) -> schemas.OpenAccessEvidence:
    """Determine open access using the OpenAlex classification."""

    oa = metadata.get("open_access") or {}
    status = oa.get("oa_status") or None

    # Preserve missing information and classify reported access.
    is_open = None if status is None else status != "closed"

    return schemas.OpenAccessEvidence(
        is_open=is_open,
        category=status,
        url=oa.get("oa_url") if is_open else None,
        source="OpenAlex"
    )

def parse_preprint(metadata: dict) -> schemas.PreprintEvidence:
    """Return the first accessible submitted manuscript with a link."""

    for item in metadata.get("locations") or []:
        if item.get("version") != "submittedVersion" or item.get("is_oa") is not True:
            continue

        url = location_url(item)
        if not url:
            continue

        source = item.get("source") or {}
        location = schemas.PreprintLocation(
            repository=source.get("display_name"), url=url
        )
        return schemas.PreprintEvidence(
            identified=True, locations=[location], source="OpenAlex"
        )

    return schemas.PreprintEvidence(identified=None, locations=[], source="OpenAlex")


def parse_publication(
    metadata: dict, requested_doi: str
) -> schemas.PublicationResponse:
    """Verify publication identity and standardize the response."""

    returned_doi = metadata.get("doi")
    if not returned_doi:
        raise ProviderError("Publication DOI is missing.")
    if normalize_doi(returned_doi) != requested_doi:
        raise DOIMismatchError("Publication identity mismatch.")

    # Extract the publication outlet and authors.
    primary = metadata.get("primary_location") or {}
    source = primary.get("source") or {}
    authors = []
    for authorship in metadata.get("authorships") or []:
        author = authorship.get("author") or {}
        if author.get("display_name"):
            authors.append(
                schemas.Author(name=author["display_name"], orcid=author.get("orcid"))
            )

    publication_metadata = schemas.PublicationMetadata(
        doi=requested_doi,
        title=metadata.get("title"),
        authors=authors,
        year=metadata.get("publication_year"),
        abstract=reconstruct_abstract(metadata.get("abstract_inverted_index")),
        publication_outlet=source.get("display_name"),
        publication_type=metadata.get("type"),
        source="OpenAlex",
    )

    # Assess each indicator independently.
    evidence = schemas.OpenScienceEvidence(
        open_access=parse_open_access(metadata), preprint=parse_preprint(metadata)
    )
    return schemas.PublicationResponse(metadata=publication_metadata, evidence=evidence)


async def request_with_retries(
    client: httpx.AsyncClient, url: str, headers: dict[str, str]
) -> httpx.Response:
    """Retry temporary failures using exponential backoff."""

    for attempt in range(MAX_ATTEMPTS):
        try:
            response = await client.get(url, headers=headers)
            if response.status_code not in RETRYABLE_STATUS_CODES:
                return response
            if "Retry-After" in response.headers or attempt == MAX_ATTEMPTS - 1:
                return response
        except (httpx.TimeoutException, httpx.ConnectError):
            if attempt == MAX_ATTEMPTS - 1:
                raise

        await asyncio.sleep(2**attempt)

    raise ProviderError("Maximum retrieval attempts exceeded.")


async def fetch_metadata(doi: str) -> dict:
    """Retrieve original publication metadata from OpenAlex."""

    # Construct the API endpoint.
    encoded_doi = quote(doi, safe="/")
    url = f"{BASE_URL}https://doi.org/{encoded_doi}"

    # Configure authentication.
    headers = {}
    api_key = os.getenv("OPENALEX_API_KEY")

    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    try:
        # Retrieve metadata using the configured retry policy.
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            response = await request_with_retries(client, url, headers)

        if response.status_code == 404:
            raise PublicationNotFoundError("Publication not found.")

        response.raise_for_status()

        # Preserve the original OpenAlex dictionary.
        metadata = response.json()

        if not isinstance(metadata, dict):
            raise ProviderError("Invalid OpenAlex response structure.")

        return metadata

    except httpx.HTTPError as error:
        raise ProviderError(
            "Unable to retrieve information from OpenAlex."
        ) from error

    except ValueError as error:
        raise ProviderError(
            "OpenAlex returned invalid JSON."
        ) from error


def standardize_publication(
    metadata: dict, doi: str
) -> schemas.PublicationResponse:
    """Standardize metadata and handle invalid provider data."""

    try:
        return parse_publication(metadata, doi)

    except (ValidationError, ValueError, TypeError, AttributeError) as error:
        raise ProviderError(
            "OpenAlex returned invalid publication metadata."
        ) from error


async def fetch_publication(doi: str) -> schemas.PublicationResponse:
    """Retrieve and standardize publication metadata."""

    metadata = await fetch_metadata(doi)

    return standardize_publication(metadata, doi)