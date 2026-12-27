"""Define publication metadata and open science evidence schemas."""

from pydantic import BaseModel

from app.schemas.evidence import IndicatorAssessment
from app.schemas.osf import OSFDiscovery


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
    """Represent the open access classification reported by OpenAlex."""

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
    """Group open science indicators and retrieval information."""

    open_access: OpenAccessEvidence | None = None
    preregistration: IndicatorAssessment | None = None
    registered_report: IndicatorAssessment | None = None
    preprint: PreprintEvidence | None = None
    open_materials: IndicatorAssessment | None = None
    open_code: IndicatorAssessment | None = None
    open_data: IndicatorAssessment | None = None
    manuscript_status: str | None = None
    osf: OSFDiscovery | None = None


class PublicationResponse(BaseModel):
    """Combine bibliographic metadata and open science evidence."""

    metadata: PublicationMetadata
    evidence: OpenScienceEvidence