"""Configure the SQLite database and SQLAlchemy sessions."""

import os
import sqlite3
from pathlib import Path

from sqlalchemy import URL, create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Use configured database storage or default to the project root.
DATABASE_PATH = Path(
    os.getenv(
        "DATABASE_PATH",
        str(Path(__file__).resolve().parents[2] / "opentrace.db")
    )
)

DATABASE_URL = URL.create(
    "sqlite",
    database=str(DATABASE_PATH),
)


# Configure communication with SQLite.
engine = create_engine(
    DATABASE_URL,
    connect_args={"autocommit": False},
)


# Enable foreign key enforcement for every connection.
@event.listens_for(engine, "connect")
def enable_foreign_keys(
    connection: sqlite3.Connection,
    connection_record: object,
) -> None:
    previous = connection.autocommit
    connection.autocommit = True

    try:
        connection.execute("PRAGMA foreign_keys=ON")
    finally:
        connection.autocommit = previous


# Configure database sessions.
SessionLocal = sessionmaker(bind=engine)


# Define the common parent class for database models.
class Base(DeclarativeBase):
    """Provide shared metadata for database tables."""