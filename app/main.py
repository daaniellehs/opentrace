"""Initialize OpenTrace, configure the database, and serve the frontend."""

import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes import router
from app.database.connection import engine
from app.database.initialize import initialize_database


# Configure application logging.
logger = logging.getLogger(__name__)


# Determine the frontend directory.
STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage database initialization and application shutdown."""

    # Initialize missing database tables during startup.
    try:
        await asyncio.to_thread(initialize_database)
        logger.info("Database initialized successfully.")

    except SQLAlchemyError:
        logger.warning(
            "Database initialization failed. "
            "Caching may be unavailable."
        )

    try:
        # Allow the application to receive requests.
        yield

    finally:
        # Release database connections during shutdown.
        await asyncio.to_thread(engine.dispose)


# Configure the FastAPI application.
app = FastAPI(
    title="OpenTrace",
    description="An API for retrieving open science evidence.",
    version="0.1.0",
    lifespan=lifespan,
)


# Register publication API endpoints.
app.include_router(router, prefix="/api/publications")


# Serve static frontend resources.
app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static",
)


@app.get("/", include_in_schema=False)
def homepage() -> FileResponse:
    """Serve the OpenTrace homepage."""

    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health_check() -> dict[str, str]:
    """Confirm that the application is running."""

    return {"status": "ok"}