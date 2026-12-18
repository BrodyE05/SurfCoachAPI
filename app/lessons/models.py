"""Tables for the Learn tab: lessons, their pages, and per-user progress."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint, Uuid, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .. import models as _core_models  # noqa: F401  (registers the users table)
from ..database import Base


class Lesson(Base):
    __tablename__ = "lessons"
    # Lookups by level and by topic are how the Learn list is filtered.
    __table_args__ = (
        Index("idx_lessons_skill_level", "skill_level"),
        Index("idx_lessons_topic", "topic"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    slug: Mapped[str] = mapped_column(String(60), unique=True)
    topic: Mapped[str] = mapped_column(String(30))
    title: Mapped[str] = mapped_column(String(100))
    summary: Mapped[str] = mapped_column(Text)
    skill_level: Mapped[str] = mapped_column(String(20))
    read_minutes: Mapped[int] = mapped_column(Integer)
    key_points: Mapped[list[str]] = mapped_column(JSONB, default=list)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    # The lesson's "book" pages, always in reading order.
    pages: Mapped[list["LessonPage"]] = relationship(
        order_by="LessonPage.position",
        cascade="all, delete-orphan",
    )


class LessonPage(Base):
    __tablename__ = "lesson_pages"
    __table_args__ = (UniqueConstraint("lesson_id", "position"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("lessons.id", ondelete="CASCADE")
    )
    position: Mapped[int] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(String(20))
    title: Mapped[str] = mapped_column(String(120))
    blocks: Mapped[list[dict]] = mapped_column(JSONB, default=list)
    videos: Mapped[list[dict]] = mapped_column(JSONB, default=list)


class LessonProgress(Base):
    __tablename__ = "lesson_progress"

    # One row per user per lesson, so finishing twice cannot create duplicates.
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("lessons.id", ondelete="CASCADE"), primary_key=True
    )
    how_completed: Mapped[str] = mapped_column(String(10))
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )