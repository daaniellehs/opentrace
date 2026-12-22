"""Define standardized manuscript retrieval results."""

from typing import Literal

from pydantic import BaseModel


class Manuscript(BaseModel):
    """Represent retrieved manuscript content and provenance."""

    status: Literal[
        "retrieved",
        "partial",
        "unavailable",
        "failed"
    ]

    text: str | None = None
    source: str | None = None
    url: str | None = None
    format: Literal["xml", "pdf"] | None = None
    version: str | None = None
    error: str | None = None