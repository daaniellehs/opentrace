"""Define and validate the structure of publication requests and responses."""

from pydantic import BaseModel


class PublicationRequest(BaseModel):
    """Define the DOI submitted by the user."""

    doi: str


class DOIResponse(BaseModel):
    """Return the validated and normalized DOI."""

    doi: str


class Author(BaseModel):
    """Represent an individual author and their optional ORCID."""

    name: str
    orcid: str | None = None


class PublicationResponse(BaseModel):
    """Represent standardized publication metadata."""

    # Publication identifiers and bibliographic information.
    doi: str
    title: str | None = None
    authors: list[Author]
    year: int | None = None
    abstract: str | None = None
    publication_outlet: str | None = None
    publication_type: str | None = None

    # Identify the metadata provider for traceability.
    source: str