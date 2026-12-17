# app/lessons/router.py
# The Learn tab's endpoints. The level lock is enforced here, not only in the
# app. A blocked request gets 403: a 401 would sign the user out.

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from ..auth.dependencies import get_current_user
from ..database import get_db
from ..models import Profile, User
from ..spots.schemas import SkillLevel
from .models import Lesson, LessonProgress
from .rules import coach_progress, coach_unlocked, is_below, is_locked
from .schemas import LessonDetail, LessonSummary, PageOut, ProgressOut

router = APIRouter(prefix="/lessons", tags=["lessons"])

LOCKED_MESSAGE = "Learn the basics first"
SKIP_MESSAGE = "Lessons at your level must be read to the end"


def current_skill(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> str:
    profile = db.get(Profile, user.id)
    if profile is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Complete your profile to see lessons."
        )
    return profile.skill


def _find_lesson(db: Session, slug: str) -> Lesson:
    lesson = db.scalar(select(Lesson).where(Lesson.slug == slug))
    if lesson is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Lesson not found")
    return lesson


def _open_lesson(db: Session, slug: str, user_skill: str) -> Lesson:
    """The lesson, only if this user is allowed to open it."""
    lesson = _find_lesson(db, slug)
    if is_locked(lesson.skill_level, user_skill):
        raise HTTPException(status.HTTP_403_FORBIDDEN, LOCKED_MESSAGE)
    return lesson


def _completed(db: Session, user_id: UUID) -> dict[UUID, str]:
    """This user's finished lessons: lesson id -> "read" or "skipped"."""
    rows = db.scalars(
        select(LessonProgress).where(LessonProgress.user_id == user_id)
    )
    return {row.lesson_id: row.how_completed for row in rows}


def _summary(lesson: Lesson, user_skill: str, how: str | None) -> LessonSummary:
    return LessonSummary(
        id=lesson.id,
        slug=lesson.slug,
        topic=lesson.topic,
        title=lesson.title,
        summary=lesson.summary,
        skill_level=lesson.skill_level,
        read_minutes=lesson.read_minutes,
        locked=is_locked(lesson.skill_level, user_skill),
        can_skip=how is None and is_below(lesson.skill_level, user_skill),
        how_completed=how,
    )


def _progress(db: Session, user_id: UUID, user_skill: str) -> ProgressOut:
    lessons = db.execute(select(Lesson.id, Lesson.skill_level)).all()
    required, completed = coach_progress(lessons, _completed(db, user_id), user_skill)
    return ProgressOut(
        skill_level=user_skill,
        required=required,
        completed=completed,
        coach_unlocked=coach_unlocked(required, completed),
    )


def _save_progress(db: Session, user_id: UUID, lesson_id: UUID, how: str) -> None:
    # One statement, so a double tap cannot create a duplicate or crash.
    statement = insert(LessonProgress).values(
        user_id=user_id, lesson_id=lesson_id, how_completed=how
    )
    key = [LessonProgress.user_id, LessonProgress.lesson_id]
    if how == "read":
        # Reading a lesson that was skipped earlier upgrades it to "read".
        statement = statement.on_conflict_do_update(
            index_elements=key, set_={"how_completed": "read"}
        )
    else:
        # Skipping never overwrites what is already there.
        statement = statement.on_conflict_do_nothing(index_elements=key)
    db.execute(statement)
    db.commit()


@router.get("", response_model=list[LessonSummary])
def list_lessons(
    skill: SkillLevel | None = None,
    user: User = Depends(get_current_user),
    user_skill: str = Depends(current_skill),
    db: Session = Depends(get_db),
) -> list[LessonSummary]:
    """Lessons in outline order. Optionally only one skill level."""
    query = select(Lesson).order_by(Lesson.sort_order)
    if skill is not None:
        query = query.where(Lesson.skill_level == skill)

    done = _completed(db, user.id)
    return [
        _summary(lesson, user_skill, done.get(lesson.id))
        for lesson in db.scalars(query)
    ]


# Must stay above "/{slug}", or "progress" would be read as a lesson slug.
@router.get("/progress", response_model=ProgressOut)
def get_progress(
    user: User = Depends(get_current_user),
    user_skill: str = Depends(current_skill),
    db: Session = Depends(get_db),
) -> ProgressOut:
    return _progress(db, user.id, user_skill)


@router.get("/{slug}", response_model=LessonDetail)
def get_lesson(
    slug: str,
    user: User = Depends(get_current_user),
    user_skill: str = Depends(current_skill),
    db: Session = Depends(get_db),
) -> LessonDetail:
    lesson = _open_lesson(db, slug, user_skill)
    how = _completed(db, user.id).get(lesson.id)
    return LessonDetail(
        **_summary(lesson, user_skill, how).model_dump(),
        key_points=lesson.key_points,
        pages=[PageOut.model_validate(page) for page in lesson.pages],
    )


@router.post("/{slug}/done", response_model=ProgressOut)
def mark_done(
    slug: str,
    user: User = Depends(get_current_user),
    user_skill: str = Depends(current_skill),
    db: Session = Depends(get_db),
) -> ProgressOut:
    lesson = _open_lesson(db, slug, user_skill)
    _save_progress(db, user.id, lesson.id, "read")
    return _progress(db, user.id, user_skill)


@router.post("/{slug}/skip", response_model=ProgressOut)
def skip_lesson(
    slug: str,
    user: User = Depends(get_current_user),
    user_skill: str = Depends(current_skill),
    db: Session = Depends(get_db),
) -> ProgressOut:
    lesson = _open_lesson(db, slug, user_skill)
    if not is_below(lesson.skill_level, user_skill):
        raise HTTPException(status.HTTP_403_FORBIDDEN, SKIP_MESSAGE)
    _save_progress(db, user.id, lesson.id, "skipped")
    return _progress(db, user.id, user_skill)