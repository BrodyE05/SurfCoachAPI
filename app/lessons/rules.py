"""Who can open, skip and finish lessons, and when the AI coach unlocks.

Pure functions with no database, so every rule is easy to test.
"""

from collections.abc import Collection, Iterable
from uuid import UUID

LEVEL_RANK = {"beginner": 0, "intermediate": 1, "expert": 2}


def is_locked(lesson_level: str, user_level: str) -> bool:
    """Lessons above the user's level cannot be opened."""
    return LEVEL_RANK[lesson_level] > LEVEL_RANK[user_level]


def is_below(lesson_level: str, user_level: str) -> bool:
    """Only lessons below the user's level can be skipped."""
    return LEVEL_RANK[lesson_level] < LEVEL_RANK[user_level]


def coach_progress(
    lessons: Iterable[tuple[UUID, str]],
    completed_ids: Collection[UUID],
    user_level: str,
) -> tuple[int, int]:
    """Count (required, completed) lessons at or below the user's level.

    `lessons` is (id, skill_level) pairs for every lesson.
    """
    required = [
        lesson_id for lesson_id, level in lessons if not is_locked(level, user_level)
    ]
    done = sum(1 for lesson_id in required if lesson_id in completed_ids)
    return len(required), done


def coach_unlocked(required: int, completed: int) -> bool:
    # With no lessons loaded there is nothing to have finished.
    return required > 0 and completed == required