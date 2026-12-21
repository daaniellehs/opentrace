from fastapi import FastAPI

from app.api.routes import router


app = FastAPI(
    title="OpenTrace",
    description="An API for retrieving open science evidence.",
    version="0.1.0"
)

app.include_router(router, prefix="/api/publications")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}