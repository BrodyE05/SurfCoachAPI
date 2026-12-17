"""The server refuses locked lessons and disallowed skips.

The database helpers are replaced, so no database is needed.
"""

from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.lessons import router

USER = SimpleNamespace(id="user-1")


@pytest.fixture
def saved(monkeypatch):
    """Records what would have been written to lesson_progress."""
    writes = []
    monkeypatch.setattr(
        router,
        "_save_progress",
        lambda db, user_id, lesson_id, how: writes.append((lesson_id, how)),
    )
    monkeypatch.setattr(router, "_progress", lambda db, user_id, skill: "progress")
    return writes


def use_lesson(monkeypatch, level: str) -> None:
    lesson = SimpleNamespace(id="lesson-1", skill_level=level)
    monkeypatch.setattr(router, "_find_lesson", lambda db, slug: lesson)


def assert_forbidden(route, skill: str, message: str) -> None:
    with pytest.raises(HTTPException) as error:
        route("any-slug", user=USER, user_skill=skill, db=None)
    assert error.value.status_code == 403
    assert error.value.detail == message


@pytest.mark.parametrize(
    "route", [router.get_lesson, router.mark_done, router.skip_lesson]
)
def test_lessons_above_level_are_refused(monkeypatch, saved, route):
    use_lesson(monkeypatch, "intermediate")
    assert_forbidden(route, "beginner", router.LOCKED_MESSAGE)
    assert saved == []


def test_cannot_skip_a_lesson_at_your_level(monkeypatch, saved):
    use_lesson(monkeypatch, "beginner")
    assert_forbidden(router.skip_lesson, "beginner", router.SKIP_MESSAGE)
    assert saved == []


def test_can_skip_a_lesson_below_your_level(monkeypatch, saved):
    use_lesson(monkeypatch, "beginner")
    router.skip_lesson("any-slug", user=USER, user_skill="intermediate", db=None)
    assert saved == [("lesson-1", "skipped")]


def test_mark_done_saves_as_read(monkeypatch, saved):
    use_lesson(monkeypatch, "beginner")
    router.mark_done("any-slug", user=USER, user_skill="beginner", db=None)
    assert saved == [("lesson-1", "read")]