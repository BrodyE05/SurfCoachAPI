"""The signed-in account: name, email, and password."""

import pytest
from sqlalchemy import text

from app.database import engine


def count_rows(table, user_id):
    """How many rows a user has in a table, straight from the database."""
    column = "id" if table == "users" else "user_id"
    with engine.connect() as connection:
        return connection.execute(
            text(f"SELECT count(*) FROM {table} WHERE {column} = :id"),
            {"id": user_id},
        ).scalar_one()


def test_read_me(client, make_user):
    user = make_user(name="Ada Surfer")
    response = client.get("/users/me", headers=user.headers)
    assert response.status_code == 200
    assert response.json()["id"] == user.id
    assert response.json()["email"] == user.email
    assert response.json()["name"] == "Ada Surfer"


def test_change_name_is_trimmed_and_saved(client, make_user):
    user = make_user()
    response = client.patch(
        "/users/me",
        json={"name": "  Ada Surfer  "},
        headers=user.headers,
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Ada Surfer"
    saved = client.get("/users/me", headers=user.headers)
    assert saved.json()["name"] == "Ada Surfer"


@pytest.mark.parametrize("name", ["", "   ", "a" * 51])
def test_invalid_name_is_rejected(client, make_user, name):
    user = make_user()
    response = client.patch("/users/me", json={"name": name}, headers=user.headers)
    assert response.status_code == 422
    assert client.get("/users/me", headers=user.headers).json()["name"] == "Test Surfer"


def test_change_email_then_login(client, make_user):
    user = make_user()
    response = client.post(
        "/users/me/email",
        json={"email": "renamed@example.com", "current_password": user.password},
        headers=user.headers,
    )
    assert response.status_code == 200
    assert response.json()["email"] == "renamed@example.com"
    assert client.post(
        "/auth/login",
        json={"email": "renamed@example.com", "password": user.password},
    ).status_code == 200
    assert client.post(
        "/auth/login",
        json={"email": user.email, "password": user.password},
    ).status_code == 401


def test_change_email_with_wrong_password_is_forbidden(client, make_user):
    user = make_user()
    # A 401 here would sign the app out.
    response = client.post(
        "/users/me/email",
        json={"email": "renamed@example.com", "current_password": "wrong-password"},
        headers=user.headers,
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Current password is incorrect"
    assert client.get("/users/me", headers=user.headers).json()["email"] == user.email


def test_change_email_to_a_taken_one_is_conflict(client, make_user):
    owner = make_user()
    other = make_user()
    response = client.post(
        "/users/me/email",
        json={"email": owner.email, "current_password": other.password},
        headers=other.headers,
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "An account with that email already exists"


def test_change_email_to_the_same_one_changes_nothing(client, make_user):
    user = make_user()
    before = client.get("/users/me", headers=user.headers).json()
    response = client.post(
        "/users/me/email",
        json={"email": user.email, "current_password": user.password},
        headers=user.headers,
    )
    assert response.status_code == 200
    assert response.json() == before


def test_change_password_then_login(client, make_user):
    user = make_user()
    new_password = "N3w-secret!"
    response = client.post(
        "/users/me/password",
        json={"current_password": user.password, "new_password": new_password},
        headers=user.headers,
    )
    assert response.status_code == 204
    assert client.post(
        "/auth/login",
        json={"email": user.email, "password": new_password},
    ).status_code == 200
    assert client.post(
        "/auth/login",
        json={"email": user.email, "password": user.password},
    ).status_code == 401


def test_wrong_current_password_keeps_the_old_one(client, make_user):
    user = make_user()
    response = client.post(
        "/users/me/password",
        json={"current_password": "wrong-password", "new_password": "N3w-secret!"},
        headers=user.headers,
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Current password is incorrect"
    assert client.post(
        "/auth/login",
        json={"email": user.email, "password": user.password},
    ).status_code == 200


def test_rejected_new_passwords(client, make_user):
    user = make_user()
    same = client.post(
        "/users/me/password",
        json={"current_password": user.password, "new_password": user.password},
        headers=user.headers,
    )
    assert same.status_code == 400
    assert same.json()["detail"] == "Choose a password different from your current one"
    weak = client.post(
        "/users/me/password",
        json={"current_password": user.password, "new_password": "sup3r-secret!"},
        headers=user.headers,
    )
    assert weak.status_code == 422
    assert client.post(
        "/auth/login",
        json={"email": user.email, "password": user.password},
    ).status_code == 200


@pytest.mark.parametrize(
    "method, path, payload",
    [
        ("get", "/users/me", None),
        ("patch", "/users/me", {"name": "Ada"}),
        ("post", "/users/me/email", {"email": "ada@example.com", "current_password": "x"}),
        (
            "post",
            "/users/me/password",
            {"current_password": "x", "new_password": "Sup3r-secret!"},
        ),
        ("post", "/users/me/delete", {"current_password": "x"}),
    ],
)
def test_account_routes_require_login(client, method, path, payload):
    kwargs = {} if payload is None else {"json": payload}
    response = getattr(client, method)(path, **kwargs)
    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


def test_delete_account_removes_the_user_and_their_data(client, make_user):
    user = make_user(skill="beginner")
    slug = client.get("/lessons", headers=user.headers).json()[0]["slug"]
    assert client.post(f"/lessons/{slug}/done", headers=user.headers).status_code == 200
    assert count_rows("users", user.id) == 1
    assert count_rows("profiles", user.id) == 1
    assert count_rows("lesson_progress", user.id) == 1

    response = client.post(
        "/users/me/delete",
        json={"current_password": user.password},
        headers=user.headers,
    )

    assert response.status_code == 204
    assert count_rows("users", user.id) == 0
    assert count_rows("profiles", user.id) == 0
    assert count_rows("lesson_progress", user.id) == 0


def test_deleted_account_cannot_log_in_or_use_its_token(client, make_user):
    user = make_user()
    client.post(
        "/users/me/delete",
        json={"current_password": user.password},
        headers=user.headers,
    )
    login = client.post(
        "/auth/login", json={"email": user.email, "password": user.password}
    )
    assert login.status_code == 401
    assert client.get("/users/me", headers=user.headers).status_code == 401


def test_delete_with_wrong_password_is_forbidden(client, make_user):
    user = make_user(skill="beginner")
    # A 401 here would sign the app out.
    response = client.post(
        "/users/me/delete",
        json={"current_password": "wrong-password"},
        headers=user.headers,
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Current password is incorrect"
    assert count_rows("users", user.id) == 1
    assert count_rows("profiles", user.id) == 1
    assert client.get("/users/me", headers=user.headers).status_code == 200


@pytest.mark.parametrize("body", [{}, {"current_password": ""}])
def test_delete_needs_a_password(client, make_user, body):
    user = make_user()
    response = client.post("/users/me/delete", json=body, headers=user.headers)
    assert response.status_code == 422
    assert count_rows("users", user.id) == 1


def test_delete_only_removes_the_signed_in_user(client, make_user):
    leaving = make_user(skill="beginner")
    staying = make_user(skill="beginner")
    slug = client.get("/lessons", headers=staying.headers).json()[0]["slug"]
    assert client.post(f"/lessons/{slug}/done", headers=staying.headers).status_code == 200

    client.post(
        "/users/me/delete",
        json={"current_password": leaving.password},
        headers=leaving.headers,
    )

    assert client.get("/users/me", headers=staying.headers).status_code == 200
    assert count_rows("profiles", staying.id) == 1
    assert count_rows("lesson_progress", staying.id) == 1


def test_email_can_be_used_again_after_deleting(client, make_user):
    user = make_user()
    client.post(
        "/users/me/delete",
        json={"current_password": user.password},
        headers=user.headers,
    )
    again = client.post(
        "/auth/signup",
        json={"email": user.email, "password": user.password, "name": "Back Again"},
    )
    assert again.status_code == 201
    assert again.json()["user_id"] != user.id