"""Define publication requests, bibliographic metadata, and open science evidence."""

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


class PublicationMetadata(BaseModel):
    """Represent standardized bibliographic metadata."""

    doi: str
    title: str | None = None
    authors: list[Author]
    year: int | None = None
    abstract: str | None = None
    publication_outlet: str | None = None
    publication_type: str | None = None
    source: str


class OpenAccessEvidence(BaseModel):
    """Represent reported open access information."""

    is_open: bool | None = None
    category: str | None = None
    url: str | None = None
    source: str


class OpenScienceEvidence(BaseModel):
    """Group open science indicators and their supporting evidence."""

    open_access: OpenAccessEvidence | None = None


class PublicationResponse(BaseModel):
    """Combine bibliographic metadata and open science evidence."""

    metadata: PublicationMetadata
    evidence: OpenScienceEvidence