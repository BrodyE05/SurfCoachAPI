from fastapi import FastAPI

from .auth.router import router as auth_router
from .profile.router import router as profile_router
from .gear.router import router as gear_router
from .lessons.router import router as lessons_router
from .spots.router import router as spots_router
from .users.router import router as users_router

# Tables are created and changed by Alembic migrations (migrations/versions),
# not here. On a new database, run `alembic upgrade head` once.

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