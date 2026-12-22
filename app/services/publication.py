"""Coordinate DOI validation and publication metadata retrieval."""

from app.integrations.openalex import fetch_publication
from app.schemas.publication import PublicationResponse
from app.services.doi import normalize_doi


async def get_publication(doi: str) -> PublicationResponse:
    """Retrieve publication metadata using a validated DOI."""

    # Validate and normalize the submitted DOI.
    normalized_doi = normalize_doi(doi)

    # Retrieve standardized publication metadata from OpenAlex.
    publication = await fetch_publication(normalized_doi)

    return publication