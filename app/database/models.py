"""Define relational database models for publications and evidence."""

from __future__ import annotations

from sqlalchemy import (
    JSON,
    CheckConstraint,
    ForeignKey,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class Publication(Base):
    """Store publication metadata and cached assessment results."""

    __tablename__ = "publications"

    # Identify publications uniquely.
    id: Mapped[int] = mapped_column(primary_key=True)
    doi: Mapped[str] = mapped_column(unique=True)

    # Store bibliographic metadata.
    title: Mapped[str | None]
    year: Mapped[int | None]
    abstract: Mapped[str | None] = mapped_column(Text)
    publication_outlet: Mapped[str | None]
    publication_type: Mapped[str | None]
    source: Mapped[str]

    # Preserve the complete API response and UTC cache timestamp.
    response: Mapped[dict] = mapped_column(JSON)
    cached_at: Mapped[int]

    # Associate authors in their original publication order.
    authorships: Mapped[list[PublicationAuthor]] = relationship(
        back_populates="publication",
        cascade="all, delete-orphan",
        order_by="PublicationAuthor.position",
    )

    # Associate open science assessments.
    assessments: Mapped[list[Assessment]] = relationship(
        back_populates="publication",
        cascade="all, delete-orphan",
    )


class Author(Base):
    """Store author identities and optional ORCIDs."""

    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    orcid: Mapped[str | None] = mapped_column(unique=True)

    # Associate authors with their publications.
    authorships: Mapped[list[PublicationAuthor]] = relationship(
        back_populates="author",
    )


class PublicationAuthor(Base):
    """Represent authorship and author order within a publication."""

    __tablename__ = "publication_authors"

    # Prevent duplicate author positions within a publication.
    __table_args__ = (
        UniqueConstraint("publication_id", "position"),
        CheckConstraint("position >= 1"),
    )

    # Define the composite primary key.
    publication_id: Mapped[int] = mapped_column(
        ForeignKey("publications.id", ondelete="CASCADE"),
        primary_key=True,
    )

    author_id: Mapped[int] = mapped_column(
        ForeignKey("authors.id"),
        primary_key=True,
    )

    position: Mapped[int]

    # Connect authorship records to publications and authors.
    publication: Mapped[Publication] = relationship(
        back_populates="authorships",
    )

    author: Mapped[Author] = relationship(
        back_populates="authorships",
    )


class Assessment(Base):
    """Store the consolidated assessment of an open science indicator."""

    __tablename__ = "assessments"

    # Allow one assessment per indicator and publication.
    __table_args__ = (
        UniqueConstraint("publication_id", "indicator"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    publication_id: Mapped[int] = mapped_column(
        ForeignKey("publications.id", ondelete="CASCADE"),
    )

    # Store the classification and associated limitations.
    indicator: Mapped[str]
    status: Mapped[str]
    limitations: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
    )

    # Connect assessments to publications and supporting evidence.
    publication: Mapped[Publication] = relationship(
        back_populates="assessments",
    )

    evidence: Mapped[list[Evidence]] = relationship(
        back_populates="assessment",
        cascade="all, delete-orphan",
    )


class Evidence(Base):
    """Store individual evidence records and their provenance."""

    __tablename__ = "evidence"

    id: Mapped[int] = mapped_column(primary_key=True)

    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"),
        index=True,
    )

    # Preserve supporting statements and classifications.
    status: Mapped[str]
    statement: Mapped[str] = mapped_column(Text)

    # Preserve the original information source.
    source: Mapped[str]
    source_url: Mapped[str | None]

    repository_urls: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
    )

    # Preserve manuscript provenance and UTC retrieval timestamp.
    manuscript_format: Mapped[str | None]
    manuscript_version: Mapped[str | None]
    retrieved_at: Mapped[int | None]

    # Associate evidence with its indicator assessment.
    assessment: Mapped[Assessment] = relationship(
        back_populates="evidence",
    )