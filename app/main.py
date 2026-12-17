from fastapi import FastAPI

from . import models  # imported so SQLAlchemy knows the User table exists
from .spots import models as spots_models  # noqa: F401  (registers the spots table)
from .lessons import models as lessons_models  # noqa: F401  (registers the lesson tables)
from .auth.router import router as auth_router
from .database import Base, engine
from .profile.router import router as profile_router
from .gear.router import router as gear_router
from .lessons.router import router as lessons_router
from .spots.router import router as spots_router
from .users.router import router as users_router

# Creates any missing tables. Fine for now; later we'll switch to migrations
# (Alembic) once the schema starts changing.
Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(gear_router)
app.include_router(lessons_router)
app.include_router(spots_router)
app.include_router(users_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}