"""Coordinate publication retrieval, caching, and open science assessment."""

import asyncio
import logging
from datetime import datetime, timezone

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.database.repository import (
    get_cached_publication,
    save_publication,
)
from app.integrations.openalex import (
    fetch_metadata,
    standardize_publication,
)
from app.schemas.evidence import Indicator
from app.schemas.publication import PublicationResponse
from app.services.doi import normalize_doi
from app.services.evidence import classify_evidence, extract_evidence
from app.services.manuscript import retrieve_manuscript
from app.services.osf import inspect_osf, verified_evidence


# Configure application logging.
logger = logging.getLogger(__name__)


# Define indicators requiring evidence assessment.
INDICATORS: tuple[Indicator, ...] = (
    "preregistration",
    "registered_report",
    "open_materials",
    "open_code",
    "open_data",
)


async def get_publication(doi: str) -> PublicationResponse:
    """Retrieve a cached publication or perform a fresh assessment."""

    # Validate and normalize the submitted DOI.
    normalized_doi = normalize_doi(doi)

    # Check for an existing, unexpired publication.
    try:
        cached = await asyncio.to_thread(
            get_cached_publication,
            normalized_doi,
        )

        if cached is not None and cached.metadata.doi == normalized_doi:
            logger.info("Publication retrieved from cache.")
            return cached

    except (SQLAlchemyError, ValidationError, ValueError):
        logger.warning("Cache lookup failed. Continuing retrieval.")

    # Retrieve and standardize publication metadata.
    metadata = await fetch_metadata(normalized_doi)
    metadata_time = datetime.now(timezone.utc)

    publication = standardize_publication(metadata, normalized_doi)

    # Retrieve available manuscript content.
    manuscript = await retrieve_manuscript(metadata)
    manuscript_time = datetime.now(timezone.utc)

    publication.evidence.manuscript_status = manuscript.status

    # Discover associated OSF registrations and research outputs.
    osf = await inspect_osf(
        publication.metadata.abstract,
        manuscript.text,
    )

    publication.evidence.osf = osf

    # Assess each indicator independently.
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
                manuscript_version=manuscript.version,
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
                source_url=f"https://doi.org/{normalized_doi}",
            )

            for item in abstract_evidence:
                item.retrieved_at = metadata_time

            evidence.extend(abstract_evidence)

        # Supplement reported evidence with OSF verification.
        evidence.extend(
            verified_evidence(osf, indicator, evidence)
        )

        # Consolidate evidence from all consulted sources.
        assessment = classify_evidence(
            indicator=indicator,
            evidence=evidence,
            retrieval_complete=manuscript.status == "retrieved",
        )

        setattr(publication.evidence, indicator, assessment)

    # Avoid caching temporary retrieval failures.
    manuscript_failed = manuscript.status == "failed"
    osf_failed = osf is not None and bool(osf.warnings)

    if not manuscript_failed and not osf_failed:
        try:
            await asyncio.to_thread(save_publication, publication)

        except SQLAlchemyError:
            logger.warning("Publication could not be cached.")

    return publication  