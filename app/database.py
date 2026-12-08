# database.py
# Connects the app to Postgres. Everything that talks to the database goes
# through the objects defined here.

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Where the database lives. Port 5433 is the computer-side port from
# docker-compose.yml. In production this comes from an environment variable;
# the fallback is the local dev database only.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://surfcoach:surfcoach_dev@localhost:5433/surfcoach",
)

# The engine manages the actual connections to Postgres.
engine = create_engine(DATABASE_URL)

# A session is one conversation with the database (queries + one commit).
# Each request gets its own session.
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """Every table class inherits from this, so SQLAlchemy can find them all."""


def get_db():
    """FastAPI dependency: opens a session for a request and always closes it
    afterward, even if the request fails."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()