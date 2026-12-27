"""Define standardized OSF resource and discovery schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.evidence import Indicator


class OSFRegistration(BaseModel):
    """Represent a publicly accessible OSF registration."""

    url: str
    title: str | None = None
    registered_at: str | None = None
    project_url: str | None = None


class OSFContainer(BaseModel):
    """Represent candidate research outputs within an OSF resource."""

    project: str
    container_id: str
    container: str
    candidates: dict[Indicator, list[str]]


class OSFDiscovery(BaseModel):
    """Consolidate OSF findings for an individual publication."""

    urls: list[str]
    checked_at: datetime
    registrations: list[OSFRegistration] = Field(default_factory=list)
    outputs: list[OSFContainer] = Field(default_factory=list)
    linked_files: dict[str, str] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)