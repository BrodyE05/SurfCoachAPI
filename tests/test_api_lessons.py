"""Lesson list, locks, skips, and coach progress."""

import pytest

from app.lessons.seed_data import LESSONS

ORDERED = sorted(LESSONS, key=lambda lesson: lesson["sort_order"])
BEGINNER_SLUGS = [lesson["slug"] for lesson in ORDERED if lesson["skill_level"] == "beginner"]
INTERMEDIATE_SLUG = next(
    lesson["slug"] for lesson in ORDERED if lesson["skill_level"] == "intermediate"
)


def lesson_row(client, headers, slug):
    listed = client.get("/lessons", headers=headers)
    assert listed.status_code == 200
    return next(row for row in listed.json() if row["slug"] == slug)


def test_lessons_require_login(client):
    slug = ORDERED[0]["slug"]
    assert client.get("/lessons").status_code == 401
    assert client.get("/lessons/progress").status_code == 401
    assert client.get(f"/lessons/{slug}").status_code == 401
    assert client.post(f"/lessons/{slug}/done").status_code == 401
    assert client.post(f"/lessons/{slug}/skip").status_code == 401


def test_lessons_without_a_profile_are_not_found(client, make_user):
    user = make_user()
    slug = ORDERED[0]["slug"]
    for path in ("/lessons", "/lessons/progress", f"/lessons/{slug}"):
        response = client.get(path, headers=user.headers)
        assert response.status_code == 404
        assert response.json()["detail"] == "Complete your profile to see lessons."


def test_list_is_in_outline_order_and_beginner_locks(client, make_user):
    user = make_user(skill="beginner")
    response = client.get("/lessons", headers=user.headers)
    assert response.status_code == 200
    body = response.json()
    assert [row["slug"] for row in body] == [lesson["slug"] for lesson in ORDERED]
    intermediate = [row for row in body if row["skill_level"] == "intermediate"]
    assert intermediate
    assert all(row["locked"] for row in intermediate)
    assert all(row["can_skip"] is False for row in body)


def test_skill_filter(client, make_user):
    user = make_user(skill="expert")
    for level in ("beginner", "intermediate", "expert"):
        response = client.get("/lessons", params={"skill": level}, headers=user.headers)
        assert response.status_code == 200
        expected = [lesson["slug"] for lesson in ORDERED if lesson["skill_level"] == level]
        assert [row["slug"] for row in response.json()] == expected


def test_lesson_opens_with_key_points_and_numbered_pages(client, make_user):
    user = make_user(skill="beginner")
    seed = next(lesson for lesson in ORDERED if lesson["slug"] == BEGINNER_SLUGS[0])
    response = client.get(f"/lessons/{seed['slug']}", headers=user.headers)
    assert response.status_code == 200
    body = response.json()
    assert body["key_points"] == seed["key_points"]
    assert [page["position"] for page in body["pages"]] == list(
        range(1, len(body["pages"]) + 1)
    )
    assert body["pages"]


def test_unknown_slug_is_not_found(client, make_user):
    user = make_user(skill="beginner")
    response = client.get("/lessons/no-such-lesson", headers=user.headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Lesson not found"


@pytest.mark.parametrize("action", ["get", "done", "skip"])
def test_locked_lesson_is_forbidden(client, make_user, action):
    user = make_user(skill="beginner")
    # A 401 here would sign the app out.
    if action == "get":
        response = client.get(f"/lessons/{INTERMEDIATE_SLUG}", headers=user.headers)
    else:
        response = client.post(
            f"/lessons/{INTERMEDIATE_SLUG}/{action}",
            headers=user.headers,
        )
    assert response.status_code == 403
    assert response.json()["detail"] == "Learn the basics first"
    progress = client.get("/lessons/progress", headers=user.headers)
    assert progress.json()["completed"] == 0
    assert lesson_row(client, user.headers, INTERMEDIATE_SLUG)["how_completed"] is None


def test_marking_done_twice_counts_once(client, make_user):
    user = make_user(skill="beginner")
    slug = BEGINNER_SLUGS[0]
    first = client.post(f"/lessons/{slug}/done", headers=user.headers)
    second = client.post(f"/lessons/{slug}/done", headers=user.headers)
    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["completed"] == 1
    assert second.json()["completed"] == 1
    assert lesson_row(client, user.headers, slug)["how_completed"] == "read"


def test_cannot_skip_a_lesson_at_your_level(client, make_user):
    user = make_user(skill="beginner")
    response = client.post(
        f"/lessons/{BEGINNER_SLUGS[0]}/skip",
        headers=user.headers,
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Lessons at your level must be read to the end"
    assert client.get("/lessons/progress", headers=user.headers).json()["completed"] == 0


def test_skip_below_your_level_then_read(client, make_user):
    user = make_user(skill="intermediate")
    slug = BEGINNER_SLUGS[0]
    first = client.post(f"/lessons/{slug}/skip", headers=user.headers)
    assert first.status_code == 200
    assert first.json()["completed"] == 1
    assert lesson_row(client, user.headers, slug)["how_completed"] == "skipped"
    second = client.post(f"/lessons/{slug}/skip", headers=user.headers)
    assert second.status_code == 200
    assert second.json()["completed"] == 1
    assert lesson_row(client, user.headers, slug)["how_completed"] == "skipped"
    read = client.post(f"/lessons/{slug}/done", headers=user.headers)
    assert read.status_code == 200
    assert read.json()["completed"] == 1
    assert lesson_row(client, user.headers, slug)["how_completed"] == "read"


def test_progress_is_per_user(client, make_user):
    first = make_user(skill="beginner")
    second = make_user(skill="beginner")
    done = client.post(f"/lessons/{BEGINNER_SLUGS[0]}/done", headers=first.headers)
    assert done.status_code == 200
    assert client.get("/lessons/progress", headers=first.headers).json()["completed"] == 1
    assert client.get("/lessons/progress", headers=second.headers).json()["completed"] == 0
    assert lesson_row(client, second.headers, BEGINNER_SLUGS[0])["how_completed"] is None


@pytest.mark.parametrize("skill", ["beginner", "intermediate", "expert"])
def test_required_lessons(client, make_user, skill):
    user = make_user(skill=skill)
    response = client.get("/lessons/progress", headers=user.headers)
    assert response.status_code == 200
    body = response.json()
    expected = len(BEGINNER_SLUGS) if skill == "beginner" else len(LESSONS)
    assert body["skill_level"] == skill
    assert body["required"] == expected
    assert body["completed"] == 0
    assert body["coach_unlocked"] is False


def test_finishing_beginner_lessons_unlocks_then_relocks(client, make_user, profile_data):
    user = make_user(skill="beginner")
    for slug in BEGINNER_SLUGS:
        response = client.post(f"/lessons/{slug}/done", headers=user.headers)
        assert response.status_code == 200
    unlocked = client.get("/lessons/progress", headers=user.headers).json()
    assert unlocked["completed"] == len(BEGINNER_SLUGS)
    assert unlocked["required"] == len(BEGINNER_SLUGS)
    assert unlocked["coach_unlocked"] is True
    saved = client.put(
        "/users/me/profile",
        json={**profile_data, "skill": "intermediate"},
        headers=user.headers,
    )
    assert saved.status_code == 200
    relocked = client.get("/lessons/progress", headers=user.headers).json()
    assert relocked["skill_level"] == "intermediate"
    assert relocked["completed"] == len(BEGINNER_SLUGS)
    assert relocked["required"] == len(LESSONS)
    assert relocked["coach_unlocked"] is False
