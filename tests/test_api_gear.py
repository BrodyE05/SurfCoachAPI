"""Gear recommendations follow the signed-in profile."""

import pytest


def test_gear_without_a_profile_is_not_found(client, make_user):
    user = make_user()
    response = client.get("/gear/recommendation", headers=user.headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Complete your profile to get gear recommendations."


def test_gear_requires_login(client):
    response = client.get("/gear/recommendation")
    assert response.status_code == 401


@pytest.mark.parametrize("skill", ["beginner", "intermediate", "expert"])
def test_recommendation_for_each_skill(client, make_user, skill):
    user = make_user(skill=skill)
    response = client.get("/gear/recommendation", headers=user.headers)
    assert response.status_code == 200
    body = response.json()
    assert body["skill"] == skill
    assert len(body["options"]) >= 1
    for option in body["options"]:
        assert set(option) == {"id", "board", "fins", "leash"}
        low, high = option["board"]["length_in"]
        assert low <= high


def test_recommendation_changes_with_the_profile(client, make_user, profile_data):
    user = make_user(skill="beginner")
    first = client.get("/gear/recommendation", headers=user.headers)
    assert first.status_code == 200
    saved = client.put(
        "/users/me/profile",
        json={**profile_data, "skill": "expert", "height_cm": 190, "weight_kg": 90},
        headers=user.headers,
    )
    assert saved.status_code == 200
    second = client.get("/gear/recommendation", headers=user.headers)
    assert second.status_code == 200
    assert second.json() != first.json()
    assert second.json()["skill"] == "expert"
