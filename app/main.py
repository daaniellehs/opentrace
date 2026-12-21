from fastapi import FastAPI

app = FastAPI(
    title="OpenTrace",
    description="An API for retrieving open science evidence.",
    version="0.1.0"
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}