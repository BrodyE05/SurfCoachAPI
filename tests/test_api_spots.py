"""Spot search: nearest first, skill filter, and rejected queries."""

import pytest

from app.spots.geo import haversine_miles
from app.spots.seed_data import SPOTS

# The fields the app reads from each spot.
APP_FIELDS = {
    "id",
    "slug",
    "name",
    "city",
    "break_type",
    "skill_level",
    "description",
    "hazards",
    "parking",
    "latitude",
    "longitude",
    "distance_miles",
}


def by_distance(lat, lng):
    return sorted(
        SPOTS,
        key=lambda spot: round(
            haversine_miles(lat, lng, spot["latitude"], spot["longitude"]), 1
        ),
    )


def test_spots_require_login(client):
    response = client.get("/spots", params={"lat": 33.19, "lng": -117.38})
    assert response.status_code == 401


def test_spots_are_nearest_first(client, make_user):
    user = make_user()
    lat, lng = 33.19, -117.38
    response = client.get("/spots", params={"lat": lat, "lng": lng}, headers=user.headers)
    assert response.status_code == 200
    body = response.json()
    expected = by_distance(lat, lng)
    assert [row["slug"] for row in body] == [spot["slug"] for spot in expected]
    assert len(body) == len(SPOTS)
    assert body[0]["city"] == "Oceanside"
    distances = [row["distance_miles"] for row in body]
    assert distances == sorted(distances)


def test_order_changes_with_position(client, make_user):
    user = make_user()
    oceanside = client.get(
        "/spots",
        params={"lat": 33.19, "lng": -117.38},
        headers=user.headers,
    ).json()
    la_jolla = client.get(
        "/spots",
        params={"lat": 32.86, "lng": -117.26},
        headers=user.headers,
    )
    assert la_jolla.status_code == 200
    body = la_jolla.json()
    assert [row["slug"] for row in body] == [
        spot["slug"] for spot in by_distance(32.86, -117.26)
    ]
    assert body[0]["name"] == "La Jolla Shores"
    assert [row["slug"] for row in body] != [row["slug"] for row in oceanside]


@pytest.mark.parametrize("skill", ["beginner", "intermediate", "expert"])
def test_skill_filter_count(client, make_user, skill):
    user = make_user()
    response = client.get(
        "/spots",
        params={"lat": 33.19, "lng": -117.38, "skill": skill},
        headers=user.headers,
    )
    assert response.status_code == 200
    expected = [spot for spot in SPOTS if spot["skill_level"] == skill]
    assert len(response.json()) == len(expected)
    assert {row["slug"] for row in response.json()} == {spot["slug"] for spot in expected}


def test_each_spot_has_the_app_fields(client, make_user):
    user = make_user()
    response = client.get(
        "/spots",
        params={"lat": 33.19, "lng": -117.38},
        headers=user.headers,
    )
    assert response.status_code == 200
    assert response.json()
    for spot in response.json():
        assert set(spot) == APP_FIELDS


@pytest.mark.parametrize(
    "params",
    [
        {"lng": -117.38},
        {"lat": 33.19},
        {"lat": 91, "lng": -117.38},
        {"lat": 33.19, "lng": 181},
        {"lat": 33.19, "lng": -117.38, "skill": "pro"},
        {"lat": 33.19, "lng": -117.38, "region": "hawaii"},
    ],
)
def test_bad_spot_query_is_rejected(client, make_user, params):
    user = make_user()
    response = client.get("/spots", params=params, headers=user.headers)
    assert response.status_code == 422
