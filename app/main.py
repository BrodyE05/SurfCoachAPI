from fastapi import FastAPI

from . import models  # imported so SQLAlchemy knows the User table exists
from .database import Base, engine

# Creates any missing tables. Fine for now; later we'll switch to migrations
# (Alembic) once the schema starts changing.
Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.get("/health")
def health_check():
    return {"status": "ok"}