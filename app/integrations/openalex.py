"""Retrieve and standardize publication metadata and evidence from OpenAlex."""

import asyncio
import os
from urllib.parse import quote

import httpx
from pydantic import ValidationError

from app.schemas import publication as schemas
from app.services.doi import normalize_doi


# Configure the OpenAlex endpoint and retry policy.
BASE_URL = "https://api.openalex.org/works/"
MAX_ATTEMPTS = 3
REQUEST_TIMEOUT = 10
RETRYABLE_STATUS_CODES = {500, 502, 503, 504}


class PublicationNotFoundError(Exception):
    """The publication could not be found."""


class ProviderError(Exception):
    """The external provider could not deliver usable information."""


class DOIMismatchError(Exception):
    """The returned DOI differs from the requested DOI."""


def reconstruct_abstract(
    inverted_index: dict[str, list[int]] | None
) -> str | None:
    """Reconstruct an abstract from an inverted index."""

    if not inverted_index:
        return None

    # Associate each word with its original positions.
    words = []

    for word, positions in inverted_index.items():
        for position in positions:
            words.append((position, word))

    # Restore the original word order.
    words.sort()

    return " ".join(word for position, word in words) or None


def parse_open_access(metadata: dict) -> schemas.OpenAccessEvidence:
    """Extract reported open access evidence from OpenAlex metadata."""

    # Retrieve the available open access information.
    open_access = metadata.get("open_access") or {}

    # Preserve missing information as unknown.
    return schemas.OpenAccessEvidence(
        is_open=open_access.get("is_oa"),
        category=open_access.get("oa_status"),
        url=open_access.get("oa_url"),
        source="OpenAlex"
    )


def parse_publication(
    metadata: dict,
    requested_doi: str
) -> schemas.PublicationResponse:
    """Convert OpenAlex metadata into an OpenTrace publication."""

    # Verify the identity of the retrieved publication.
    returned_doi = metadata.get("doi")

    if not returned_doi:
        raise ProviderError("Publication DOI is missing.")

    if normalize_doi(returned_doi) != requested_doi:
        raise DOIMismatchError("Publication identity mismatch.")

    # Identify the primary publication outlet.
    primary_location = metadata.get("primary_location") or {}
    source = primary_location.get("source") or {}

    # Extract author names and available ORCIDs.
    authors = []

    for authorship in metadata.get("authorships") or []:
        author = authorship.get("author") or {}

        if author.get("display_name"):
            authors.append(
                schemas.Author(
                    name=author["display_name"],
                    orcid=author.get("orcid")
                )
            )

    # Standardize bibliographic metadata.
    publication_metadata = schemas.PublicationMetadata(
        doi=requested_doi,
        title=metadata.get("title"),
        authors=authors,
        year=metadata.get("publication_year"),
        abstract=reconstruct_abstract(
            metadata.get("abstract_inverted_index")
        ),
        publication_outlet=source.get("display_name"),
        publication_type=metadata.get("type"),
        source="OpenAlex"
    )

    # Collect open science evidence.
    evidence = schemas.OpenScienceEvidence(
        open_access=parse_open_access(metadata)
    )

    # Combine metadata and evidence into the publication response.
    return schemas.PublicationResponse(
        metadata=publication_metadata,
        evidence=evidence
    )


async def request_with_retries(
    client: httpx.AsyncClient,
    url: str,
    headers: dict[str, str]
) -> httpx.Response:
    """Retry temporary retrieval failures using exponential backoff."""

    for attempt in range(MAX_ATTEMPTS):
        try:
            response = await client.get(url, headers=headers)

            # Stop retrying when the response is not a temporary failure.
            if response.status_code not in RETRYABLE_STATUS_CODES:
                return response

            # Respect explicit provider instructions to delay requests.
            if "Retry-After" in response.headers:
                return response

            # Return the final unsuccessful response for error handling.
            if attempt == MAX_ATTEMPTS - 1:
                return response

        except (httpx.TimeoutException, httpx.ConnectError):
            # Propagate the original exception after the final attempt.
            if attempt == MAX_ATTEMPTS - 1:
                raise

        # Increase the waiting time between consecutive attempts.
        await asyncio.sleep(2 ** attempt)

    raise ProviderError("Maximum retrieval attempts exceeded.")


async def fetch_publication(doi: str) -> schemas.PublicationResponse:
    """Retrieve publication metadata asynchronously from OpenAlex."""

    # Construct the API endpoint using a URL-encoded DOI.
    encoded_doi = quote(doi, safe="/")
    url = f"{BASE_URL}https://doi.org/{encoded_doi}"

    # Configure optional authentication through an environment variable.
    headers = {}
    api_key = os.getenv("OPENALEX_API_KEY")

    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    try:
        # Retrieve the publication using the configured retry policy.
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            response = await request_with_retries(client, url, headers)

        # Distinguish missing publications from other HTTP failures.
        if response.status_code == 404:
            raise PublicationNotFoundError(
                "Publication not found."
            )

        response.raise_for_status()

        # Deserialize and standardize the retrieved metadata.
        metadata = response.json()

        return parse_publication(metadata, doi)

    except httpx.HTTPError as error:
        raise ProviderError(
            "Unable to retrieve information from OpenAlex."
        ) from error

    except (ValidationError, ValueError, TypeError, AttributeError) as error:
        raise ProviderError(
            "OpenAlex returned invalid publication metadata."
        ) from error