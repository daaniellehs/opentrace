"""Define API endpoints for DOI validation and publication retrieval."""

from fastapi import APIRouter, HTTPException

from app.integrations.openalex import (
    DOIMismatchError,
    ProviderError,
    PublicationNotFoundError
)
from app.schemas.publication import (
    DOIResponse,
    PublicationRequest,
    PublicationResponse
)
from app.services.doi import normalize_doi
from app.services.publication import get_publication


# Group publication-related API endpoints.
router = APIRouter()


@router.post("/validate", response_model=DOIResponse)
def validate_doi(request: PublicationRequest) -> DOIResponse:
    """Validate and normalize a submitted DOI."""

    # Validate the submitted DOI.
    try:
        normalized_doi = normalize_doi(request.doi)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    return DOIResponse(doi=normalized_doi)


@router.post("/search", response_model=PublicationResponse)
async def search_publication(
    request: PublicationRequest
) -> PublicationResponse:
    """Retrieve publication metadata using a submitted DOI."""

    # Request publication metadata through the service layer.
    try:
        return await get_publication(request.doi)

    # Translate application exceptions into HTTP responses.
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except PublicationNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail="Publication not found."
        ) from error

    except DOIMismatchError as error:
        raise HTTPException(
            status_code=502,
            detail="The retrieved publication does not match the requested DOI."
        ) from error

    except ProviderError as error:
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve publication information."
        ) from error