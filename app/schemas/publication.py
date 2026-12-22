"""Define publication requests, bibliographic metadata, and open science evidence."""

from pydantic import BaseModel


class PublicationRequest(BaseModel):
    """Define the DOI submitted by the user."""

    doi: str


class DOIResponse(BaseModel):
    """Return the validated and normalized DOI."""

    doi: str


class Author(BaseModel):
    """Represent an author and their optional ORCID."""

    name: str
    orcid: str | None = None


class PublicationMetadata(BaseModel):
    """Represent bibliographic metadata."""

    doi: str
    title: str | None = None
    authors: list[Author]
    year: int | None = None
    abstract: str | None = None
    publication_outlet: str | None = None
    publication_type: str | None = None
    source: str


class OpenAccessEvidence(BaseModel):
    """Report access to accepted or published versions under OpenTrace rules."""

    is_open: bool | None = None
    category: str | None = None
    url: str | None = None
    source: str


class PreprintLocation(BaseModel):
    """Represent a potential preprint location."""

    repository: str | None = None
    url: str


class PreprintEvidence(BaseModel):
    """Represent reported preprint evidence."""

    identified: bool | None = None
    locations: list[PreprintLocation]
    source: str


class OpenScienceEvidence(BaseModel):
    """Group open science indicators."""

    open_access: OpenAccessEvidence | None = None
    preprint: PreprintEvidence | None = None


class PublicationResponse(BaseModel):
    """Combine bibliographic metadata and open science evidence."""

    metadata: PublicationMetadata
    evidence: OpenScienceEvidence
