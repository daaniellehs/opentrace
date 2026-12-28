"""Initialize the relational database."""

from app.database import models
from app.database.connection import Base, engine


def initialize_database() -> None:
    """Create missing database tables."""

    Base.metadata.create_all(engine)


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully.")