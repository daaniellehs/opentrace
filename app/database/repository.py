"""Manage publication storage, retrieval, and cache expiration."""

from time import time

from sqlalchemy import delete, select

from app.database.connection import SessionLocal
from app.database.models import (
    Assessment,
    Author,
    Evidence,
    Publication,
    PublicationAuthor,
)
from app.schemas.publication import PublicationResponse


# Configure the default cache lifetime in seconds.
CACHE_LIFETIME = 24 * 60 * 60

INDICATORS = (
    "preregistration",
    "registered_report",
    "open_materials",
    "open_code",
    "open_data",
)


def get_cached_publication(
    doi: str,
    max_age: int = CACHE_LIFETIME,
) -> PublicationResponse | None:
    """Retrieve a publication if its cached response is still valid."""

    # Determine the earliest acceptable cache timestamp.
    cutoff = int(time()) - max_age

    # Retrieve the stored response using the normalized DOI.
    with SessionLocal() as session:
        payload = session.scalar(
            select(Publication.response).where(
                Publication.doi == doi,
                Publication.cached_at > cutoff,
            )
        )

    if payload is None:
        return None

    # Validate the cached response against the publication schema.
    return PublicationResponse.model_validate(payload)


def save_publication(result: PublicationResponse) -> None:
    """Store or refresh a publication within a single transaction."""

    metadata = result.metadata

    with SessionLocal.begin() as session:

        # Identify an existing publication.
        publication = session.scalar(
            select(Publication).where(
                Publication.doi == metadata.doi
            )
        )

        old_author_ids = []

        # Create a new publication or prepare an existing one for refresh.
        if publication is None:
            publication = Publication(doi=metadata.doi)
            session.add(publication)

        else:
            old_author_ids = [
                link.author_id
                for link in publication.authorships
            ]

            publication.authorships.clear()
            publication.assessments.clear()

            session.flush()

        # Store bibliographic metadata.
        publication.title = metadata.title
        publication.year = metadata.year
        publication.abstract = metadata.abstract
        publication.publication_outlet = metadata.publication_outlet
        publication.publication_type = metadata.publication_type
        publication.source = metadata.source

        # Cache the complete standardized response.
        publication.response = result.model_dump(mode="json")
        publication.cached_at = int(time())

        # Associate authors while preserving their original order.
        seen_orcids = set()

        for position, item in enumerate(metadata.authors, start=1):
            orcid = item.orcid or None

            if orcid and orcid in seen_orcids:
                continue

            author = None

            # Reuse existing authors with matching ORCIDs.
            if orcid:
                seen_orcids.add(orcid)

                author = session.scalar(
                    select(Author).where(
                        Author.orcid == orcid
                    )
                )

            if author is None:
                author = Author(
                    name=item.name,
                    orcid=orcid,
                )

            publication.authorships.append(
                PublicationAuthor(
                    author=author,
                    position=position,
                )
            )

        # Remove previously associated authors without publications.
        if old_author_ids:
            session.flush()

            session.execute(
                delete(Author).where(
                    Author.id.in_(old_author_ids),
                    ~Author.authorships.any(),
                )
            )

        # Store consolidated indicator assessments.
        for indicator in INDICATORS:
            item = getattr(result.evidence, indicator)

            if item is None:
                continue

            assessment = Assessment(
                indicator=indicator,
                status=item.status,
                limitations=item.limitations,
            )

            publication.assessments.append(assessment)

            # Preserve individual evidence records and provenance.
            for record in item.evidence:
                fields = record.model_dump(
                    mode="json",
                    exclude={"indicator", "retrieved_at"},
                )

                assessment.evidence.append(
                    Evidence(
                        **fields,
                        retrieved_at=(
                            int(record.retrieved_at.timestamp())
                            if record.retrieved_at else None
                        ),
                    )
                )

        # Store the OpenAlex open access classification.
        open_access = result.evidence.open_access

        if open_access is not None:
            publication.assessments.append(
                Assessment(
                    indicator="open_access",
                    status=open_access.category or "unknown",
                )
            )

        # Store preprint identification.
        preprint = result.evidence.preprint

        if preprint is not None:
            publication.assessments.append(
                Assessment(
                    indicator="preprint",
                    status=(
                        "identified"
                        if preprint.identified
                        else "no_evidence_found"
                    ),
                )
            )