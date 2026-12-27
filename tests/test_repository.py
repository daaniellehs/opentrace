"""Test relational database storage and publication caching."""

import pytest
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from app.database import repository
from app.database.connection import Base, enable_foreign_keys
from app.database.models import (
    Assessment,
    Author,
    Evidence,
    Publication,
    PublicationAuthor,
)
from app.schemas.publication import PublicationResponse
from app.services import publication as service



@pytest.fixture
def database(tmp_path, monkeypatch):
    """Create an isolated SQLite database for each test."""

    # Configure a temporary database.
    path = tmp_path / "test.db"

    engine = create_engine(
        f"sqlite:///{path}",
        connect_args={"autocommit": False},
    )

    event.listen(engine, "connect", enable_foreign_keys)

    Base.metadata.create_all(engine)

    # Redirect repository operations to the temporary database.
    sessions = sessionmaker(bind=engine)

    monkeypatch.setattr(repository, "SessionLocal", sessions)

    yield sessions

    engine.dispose()


@pytest.fixture
def publication():
    """Create a representative publication response."""

    return PublicationResponse.model_validate({
        "metadata": {
            "doi": "10.1234/example",
            "title": "Example publication",
            "authors": [
                {
                    "name": "First Author",
                    "orcid": "https://orcid.org/0000-0002-7834-495X",
                },
                {
                    "name": "Second Author",
                    "orcid": None,
                },
            ],
            "year": 2025,
            "source": "OpenAlex",
        },
        "evidence": {
            "open_data": {
                "indicator": "open_data",
                "status": "adoption_reported",
                "evidence": [
                    {
                        "indicator": "open_data",
                        "status": "adoption_reported",
                        "statement": "Data are publicly available.",
                        "source": "Manuscript",
                    }
                ],
                "limitations": [],
            },
            "manuscript_status": "retrieved",
        },
    })


def test_missing_publication(database):
    """Return None when a publication is absent."""

    result = repository.get_cached_publication("10.1234/missing")

    assert result is None


def test_save_and_retrieve(database, publication):
    """Preserve the complete publication response."""

    repository.save_publication(publication)

    result = repository.get_cached_publication(
        publication.metadata.doi
    )

    assert result == publication


def test_expired_cache(database, publication):
    """Reject expired publication records."""

    repository.save_publication(publication)

    result = repository.get_cached_publication(
        publication.metadata.doi,
        max_age=0,
    )

    assert result is None


def test_prevent_duplicate_records(database, publication):
    """Prevent duplicate records during repeated retrieval."""

    repository.save_publication(publication)
    repository.save_publication(publication)

    with database() as session:
        for model, expected in [
            (Publication, 1),
            (Author, 2),
            (PublicationAuthor, 2),
            (Assessment, 1),
            (Evidence, 1),
        ]:
            count = session.scalar(
                select(func.count()).select_from(model)
            )

            assert count == expected


def test_refresh_publication(database, publication):
    """Replace outdated publication information."""

    repository.save_publication(publication)

    publication.metadata.title = "Updated publication"

    repository.save_publication(publication)

    result = repository.get_cached_publication(
        publication.metadata.doi
    )

    assert result.metadata.title == "Updated publication"


def test_preserve_author_order(database, publication):
    """Preserve the original authorship order."""

    repository.save_publication(publication)

    with database() as session:
        record = session.scalar(select(Publication))

        names = [
            link.author.name
            for link in record.authorships
        ]

        assert names == ["First Author", "Second Author"]


def test_preserve_evidence(database, publication):
    """Preserve evidence statements and source information."""

    repository.save_publication(publication)

    with database() as session:
        record = session.scalar(select(Evidence))

        assert record.source == "Manuscript"
        assert record.statement == "Data are publicly available."
        assert record.assessment.indicator == "open_data"


@pytest.fixture
def external_retrieval(monkeypatch, publication):
    """Simulate successful external publication retrieval."""

    manuscript = SimpleNamespace(
        status="retrieved",
        text=None,
        url=None,
        format="xml",
        version=None,
    )

    monkeypatch.setattr(
        service, "fetch_metadata", AsyncMock(return_value={})
    )

    monkeypatch.setattr(
        service, "standardize_publication",
        Mock(return_value=publication),
    )

    monkeypatch.setattr(
        service, "retrieve_manuscript",
        AsyncMock(return_value=manuscript),
    )

    monkeypatch.setattr(
        service, "inspect_osf", AsyncMock(return_value=None)
    )

    return manuscript


@pytest.mark.anyio
async def test_cache_write_failure(
    database,
    external_retrieval,
    monkeypatch,
):
    """Return publication results despite database write failure."""

    save = Mock(
        side_effect=OperationalError(
            "Database unavailable",
            {},
            Exception("Write failed"),
        )
    )

    monkeypatch.setattr(service, "save_publication", save)

    result = await service.get_publication("10.1234/example")

    assert result.metadata.doi == "10.1234/example"
    save.assert_called_once()


@pytest.mark.anyio
async def test_failed_manuscript_not_cached(
    database,
    external_retrieval,
):
    """Prevent caching following manuscript retrieval failures."""

    external_retrieval.status = "failed"

    result = await service.get_publication("10.1234/example")

    assert result.metadata.doi == "10.1234/example"
    assert repository.get_cached_publication("10.1234/example") is None


@pytest.mark.anyio
async def test_successful_retrieval_cached(
    database,
    external_retrieval,
):
    """Store successfully retrieved publications automatically."""

    result = await service.get_publication("10.1234/example")

    cached = repository.get_cached_publication("10.1234/example")

    assert cached == result