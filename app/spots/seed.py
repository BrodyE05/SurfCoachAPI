"""Load the spots list into the database.

Run from the surfcoach-api folder (with the venv active):

    python -m app.spots.seed

Safe to run more than once: spots are matched by slug, so existing rows are
updated and new ones are inserted. Nothing is deleted.
"""

from sqlalchemy import select

from ..database import SessionLocal
from .models import Spot
from .seed_data import SPOTS

ALLOWED_LEVELS = {"beginner", "intermediate", "expert"}


def seed() -> None:
    slugs = [s["slug"] for s in SPOTS]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("Duplicate slug in seed_data.py")
    for s in SPOTS:
        if s["skill_level"] not in ALLOWED_LEVELS:
            raise SystemExit(f"Bad skill_level for {s['slug']}: {s['skill_level']}")

    created = 0
    updated = 0
    with SessionLocal() as db:
        existing = {sp.slug: sp for sp in db.scalars(select(Spot))}
        for data in SPOTS:
            spot = existing.get(data["slug"])
            if spot is None:
                db.add(Spot(**data))
                created += 1
            else:
                for key, value in data.items():
                    setattr(spot, key, value)
                updated += 1
        db.commit()

    print(f"Spots seeded: {created} created, {updated} updated.")


if __name__ == "__main__":
    seed()
