"""Signup, login and the "who is calling?" check, through the real API."""

from datetime import datetime, timedelta, timezone

import jwt
import pytest
from sqlalchemy import text

from app.auth.security import ALGORITHM, SECRET_KEY
from app.database import engine

STRONG = "Sup3r-secret!"


def signup(client, email="ada@example.com", password=STRONG, name="Ada"):
    return client.post(
        "/auth/signup", json={"email": email, "password": password, "name": name}
    )


def login(client, email="ada@example.com", password=STRONG):
    return client.post("/auth/login", json={"email": email, "password": password})


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_signup_returns_a_working_token(client):
    response = signup(client)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ada@example.com"
    assert body["token_type"] == "bearer"

    me = client.get("/users/me", headers={"Authorization": f"Bearer {body['access_token']}"})
    assert me.status_code == 200
    assert me.json()["name"] == "Ada"


def test_signup_stores_a_hash_not_the_password(client):
    signup(client)
    with engine.connect() as connection:
        stored = connection.scalar(
            text("SELECT hashed_password FROM users WHERE email = 'ada@example.com'")
        )
    assert stored != STRONG
    assert stored.startswith("$argon2")


def test_signup_lowercases_the_email(client):
    response = signup(client, email="Ada@Example.COM")
    assert response.status_code == 201
    assert response.json()["email"] == "ada@example.com"


def test_duplicate_email_is_refused_even_in_another_case(client):
    assert signup(client).status_code == 201
    again = signup(client, email="ADA@example.com")
    assert again.status_code == 409
    assert again.json()["detail"] == "An account with that email already exists"


@pytest.mark.parametrize(
    "body",
    [
        {"email": "ada@example.com", "password": "weak", "name": "Ada"},
        {"email": "ada@example.com", "password": "sup3r-secret!", "name": "Ada"},
        {"email": "not-an-email", "password": STRONG, "name": "Ada"},
        {"email": "ada@example.com", "password": STRONG, "name": "   "},
        {"email": "ada@example.com", "password": STRONG},
    ],
)
def test_bad_signups_are_rejected(client, body):
    assert client.post("/auth/signup", json=body).status_code == 422


def test_login_works_and_ignores_email_case(client):
    signup(client)
    for email in ("ada@example.com", "ADA@Example.com"):
        response = login(client, email=email)
        assert response.status_code == 200
        assert response.json()["email"] == "ada@example.com"


def test_wrong_password_and_unknown_email_look_the_same(client):
    signup(client)
    wrong_password = login(client, password="Wr0ng-password!")
    unknown_email = login(client, email="nobody@example.com")
    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


def test_login_does_not_apply_signup_strength_rules(client):
    # A short wrong password is just "incorrect" (401), not a validation error.
    signup(client)
    assert login(client, password="weak").status_code == 401


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Bearer not-a-token"},
        {"Authorization": "Basic abc"},
    ],
)
def test_protected_routes_refuse_missing_or_bad_tokens(client, headers):
    assert client.get("/users/me", headers=headers).status_code == 401


def test_expired_token_is_refused(client, make_user):
    user = make_user()
    expired = jwt.encode(
        {"sub": user.id, "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    response = client.get("/users/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401


def test_token_signed_with_another_secret_is_refused(client, make_user):
    user = make_user()
    forged = jwt.encode(
        {"sub": user.id, "exp": datetime.now(timezone.utc) + timedelta(days=1)},
        "some-other-secret-some-other-secret",
        algorithm=ALGORITHM,
    )
    response = client.get("/users/me", headers={"Authorization": f"Bearer {forged}"})
    assert response.status_code == 401


def test_token_for_a_deleted_user_is_refused(client, make_user):
    user = make_user()
    with engine.begin() as connection:
        connection.execute(text("DELETE FROM users WHERE email = :email"), {"email": user.email})
    assert client.get("/users/me", headers=user.headers).status_code == 401