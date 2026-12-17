"""Load the lessons into the database.

Run from the surfcoach-api folder (with the venv active):

    python -m app.lessons.seed

Safe to run more than once: lessons are matched by slug, so existing rows are
updated and new ones are inserted. A lesson keeps its id, so users keep their
progress. Each lesson's pages are replaced. No lesson is deleted.
"""

from sqlalchemy import select

from ..database import SessionLocal
from .models import Lesson, LessonPage
from .schemas import LessonContent
from .seed_data import LESSONS


def load_content() -> list[LessonContent]:
    """Check every lesson before anything touches the database."""
    lessons = [LessonContent.model_validate(data) for data in LESSONS]
    slugs = [lesson.slug for lesson in lessons]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("Duplicate slug in seed_data.py")
    return lessons


def seed() -> None:
    content = load_content()
    created = 0
    updated = 0

    with SessionLocal() as db:
        existing = {row.slug: row for row in db.scalars(select(Lesson))}
        for item in content:
            fields = item.model_dump(exclude={"pages"})
            lesson = existing.get(item.slug)
            if lesson is None:
                lesson = Lesson(**fields)
                db.add(lesson)
                created += 1
            else:
                for key, value in fields.items():
                    setattr(lesson, key, value)
                # Delete the old pages first, so the new ones can reuse
                # their positions.
                lesson.pages.clear()
                db.flush()
                updated += 1

            lesson.pages.extend(
                LessonPage(position=position, **page.model_dump())
                for position, page in enumerate(item.pages, start=1)
            )
        db.commit()

    print(f"Lessons seeded: {created} created, {updated} updated.")


if __name__ == "__main__":
    seed()