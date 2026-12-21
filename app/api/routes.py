from fastapi import APIRouter, HTTPException

from app.schemas.publication import (
    DOIResponse,
    PublicationRequest
)
from app.services.doi import normalize_doi


router = APIRouter()


@router.post("/validate", response_model=DOIResponse)
def validate_doi(request: PublicationRequest) -> DOIResponse:
    """Validate and normalize a submitted DOI."""

    try:
        normalized_doi = normalize_doi(request.doi)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    return DOIResponse(doi=normalized_doi)