"""Saving and reading the signed-in user's profile."""

from uuid import UUID

import pytest
from sqlalchemy import text

from app.database import engine


def test_missing_profile_is_not_found(client, make_user):
    user = make_user()
    response = client.get("/users/me/profile", headers=user.headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Profile not set up yet"


def test_save_then_read(client, make_user, profile_data):
    user = make_user()
    saved = client.put("/users/me/profile", json=profile_data, headers=user.headers)
    assert saved.status_code == 200
    assert saved.json()["height_cm"] == profile_data["height_cm"]
    assert saved.json()["weight_kg"] == profile_data["weight_kg"]
    assert saved.json()["skill"] == profile_data["skill"]
    assert saved.json()["region"] == profile_data["region"]
    read = client.get("/users/me/profile", headers=user.headers)
    assert read.status_code == 200
    assert read.json() == saved.json()


def test_saving_again_replaces_and_keeps_one_row(client, make_user, profile_data):
    user = make_user()
    first = client.put("/users/me/profile", json=profile_data, headers=user.headers)
    assert first.status_code == 200
    replacement = {**profile_data, "height_cm": 180, "skill": "expert"}
    second = client.put("/users/me/profile", json=replacement, headers=user.headers)
    assert second.status_code == 200
    read = client.get("/users/me/profile", headers=user.headers)
    assert read.json()["height_cm"] == 180
    assert read.json()["skill"] == "expert"
    with engine.connect() as connection:
        count = connection.execute(
            text("SELECT count(*) FROM profiles WHERE user_id = :user_id"),
            {"user_id": UUID(user.id)},
        ).scalar_one()
    assert count == 1


@pytest.mark.parametrize(
    "field, value",
    [
        ("height_cm", 99),
        ("height_cm", 251),
        ("weight_kg", 29.9),
        ("weight_kg", 250.1),
        ("skill", "pro"),
        ("region", "Hawaii"),
        ("region", "southern california"),
        ("region", ""),
    ],
)
def test_invalid_profile_is_rejected(client, make_user, profile_data, field, value):
    user = make_user()
    response = client.put(
        "/users/me/profile",
        json={**profile_data, field: value},
        headers=user.headers,
    )
    assert response.status_code == 422


def test_each_missing_field_is_rejected(client, make_user, profile_data):
    user = make_user()
    for field in ("height_cm", "weight_kg", "skill", "region"):
        payload = {key: value for key, value in profile_data.items() if key != field}
        response = client.put(
            "/users/me/profile",
            json=payload,
            headers=user.headers,
        )
        assert response.status_code == 422


def test_one_user_cannot_read_anothers_profile(client, make_user, profile_data):
    owner = make_user()
    saved = client.put(
        "/users/me/profile",
        json={**profile_data, "height_cm": 201},
        headers=owner.headers,
    )
    assert saved.status_code == 200
    other = make_user()
    response = client.get("/users/me/profile", headers=other.headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Profile not set up yet"


def test_legacy_region_can_be_read(client, make_user):
    user = make_user()
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO profiles (user_id, height_cm, weight_kg, skill, region) "
                "VALUES (:user_id, 178, 72.5, 'beginner', 'Oceanside, CA')"
            ),
            {"user_id": UUID(user.id)},
        )
    response = client.get("/users/me/profile", headers=user.headers)
    assert response.status_code == 200
    assert response.json()["region"] == "Oceanside, CA"


def test_profile_routes_require_login(client, profile_data):
    assert client.get("/users/me/profile").status_code == 401
    assert client.put("/users/me/profile", json=profile_data).status_code == 401
