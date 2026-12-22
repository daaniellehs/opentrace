"""Initialize the OpenTrace API and register its routes."""

from fastapi import FastAPI

from app.api.routes import router


# Initialize the FastAPI application and define its metadata.
app = FastAPI(
    title="OpenTrace",
    description="An API for retrieving open science evidence.",
    version="0.1.0"
)

# Register publication endpoints under a shared URL prefix.
app.include_router(router, prefix="/api/publications")


@app.get("/health")
def health_check() -> dict[str, str]:
    """Confirm that the API is running and responsive."""

    return {"status": "ok"}