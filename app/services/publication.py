"""Coordinate publication retrieval and open science assessment."""

from datetime import datetime, timezone

from app.integrations.openalex import (
    fetch_metadata,
    standardize_publication
)
from app.schemas.evidence import Indicator
from app.schemas.publication import PublicationResponse
from app.services.doi import normalize_doi
from app.services.evidence import classify_evidence, extract_evidence
from app.services.manuscript import retrieve_manuscript


# Define indicators requiring textual evidence.
INDICATORS: tuple[Indicator, ...] = (
    "preregistration",
    "registered_report",
    "open_materials",
    "open_code",
    "open_data"
)


async def get_publication(doi: str) -> PublicationResponse:
    """Retrieve publication information and assess open science evidence."""

    # Validate and normalize the submitted DOI.
    normalized_doi = normalize_doi(doi)

    # Retrieve and standardize publication metadata.
    metadata = await fetch_metadata(normalized_doi)
    metadata_time = datetime.now(timezone.utc)

    publication = standardize_publication(
        metadata, normalized_doi
    )

    # Retrieve available manuscript content.
    manuscript = await retrieve_manuscript(metadata)
    manuscript_time = datetime.now(timezone.utc)

    publication.evidence.manuscript_status = manuscript.status

    # Assess each manuscript-based indicator independently.
    for indicator in INDICATORS:
        evidence = []

        # Extract evidence from the manuscript.
        if manuscript.text:
            manuscript_evidence = extract_evidence(
                text=manuscript.text,
                indicator=indicator,
                source="Manuscript",
                source_url=manuscript.url,
                manuscript_format=manuscript.format,
                manuscript_version=manuscript.version
            )

            for item in manuscript_evidence:
                item.retrieved_at = manuscript_time

            evidence.extend(manuscript_evidence)

        # Extract evidence from the abstract.
        if publication.metadata.abstract:
            abstract_evidence = extract_evidence(
                text=publication.metadata.abstract,
                indicator=indicator,
                source="Abstract (OpenAlex)",
                source_url=f"https://doi.org/{normalized_doi}"
            )

            for item in abstract_evidence:
                item.retrieved_at = metadata_time

            evidence.extend(abstract_evidence)

        # Consolidate evidence into an indicator assessment.
        assessment = classify_evidence(
            indicator=indicator,
            evidence=evidence,
            retrieval_complete=manuscript.status == "retrieved"
        )

        # Assign the assessment to the corresponding response field.
        setattr(publication.evidence, indicator, assessment)

    return publication