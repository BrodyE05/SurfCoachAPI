"""Level lock, skip and AI coach unlock rules. No database needed."""

import pytest

from app.lessons.rules import coach_progress, coach_unlocked, is_below, is_locked
from app.lessons.seed import load_content

# (id, level) for the real lessons; the slug stands in for the id.
LESSONS = [(lesson.slug, lesson.skill_level) for lesson in load_content()]
BEGINNER = {slug for slug, level in LESSONS if level == "beginner"}
EVERY = {slug for slug, _ in LESSONS}


@pytest.mark.parametrize(
    "lesson, user, locked, below",
    [
        ("beginner", "beginner", False, False),
        ("intermediate", "beginner", True, False),
        ("expert", "intermediate", True, False),
        ("beginner", "intermediate", False, True),
        ("intermediate", "intermediate", False, False),
        ("intermediate", "expert", False, True),
    ],
)
def test_lock_and_skip_levels(lesson, user, locked, below):
    assert is_locked(lesson, user) is locked
    assert is_below(lesson, user) is below


@pytest.mark.parametrize(
    "user, required", [("beginner", 12), ("intermediate", 14), ("expert", 14)]
)
def test_required_lessons_per_level(user, required):
    assert coach_progress(LESSONS, set(), user) == (required, 0)


def test_beginner_unlocks_after_the_beginner_lessons():
    assert coach_unlocked(*coach_progress(LESSONS, BEGINNER, "beginner"))


def test_moving_up_locks_the_coach_again():
    required, completed = coach_progress(LESSONS, BEGINNER, "intermediate")
    assert (required, completed) == (14, 12)
    assert not coach_unlocked(required, completed)
    assert coach_unlocked(*coach_progress(LESSONS, EVERY, "intermediate"))


def test_moving_down_keeps_progress():
    assert coach_progress(LESSONS, EVERY, "beginner") == (12, 12)


def test_no_lessons_means_locked():
    assert not coach_unlocked(*coach_progress([], set(), "beginner"))