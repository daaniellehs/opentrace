"""Define standardized open science evidence structures."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# Define supported manuscript-based indicators.
Indicator = Literal[
    "preregistration",
    "registered_report",
    "open_materials",
    "open_code",
    "open_data"
]


# Define possible assessment outcomes.
EvidenceStatus = Literal[
    "adoption_verified",
    "adoption_reported",
    "not_adopted",
    "no_evidence_found",
    "retrieval_incomplete",
    "conflicting_evidence",
    "not_applicable",
    "not_assessed"
]


class Evidence(BaseModel):
    """Represent an individual piece of supporting evidence."""

    indicator: Indicator
    status: EvidenceStatus
    statement: str
    source: str
    source_url: str | None = None
    repository_urls: list[str] = Field(default_factory=list)
    manuscript_format: str | None = None
    manuscript_version: str | None = None
    retrieved_at: datetime | None = None


class IndicatorAssessment(BaseModel):
    """Consolidate evidence associated with one indicator."""

    indicator: Indicator
    status: EvidenceStatus = "not_assessed"
    evidence: list[Evidence] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)