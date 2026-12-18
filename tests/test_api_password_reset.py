"""Forgot password: ask for a code by email, then set a new password with it."""

import pytest
from sqlalchemy import text

from app.database import engine

NEW_PASSWORD = "N3w-secret!"
INVALID_CODE = "That code is incorrect or has expired."


def ask_for_code(client, email):
    return client.post("/auth/forgot-password", json={"email": email})


def reset(client, email, code, password=NEW_PASSWORD):
    return client.post(
        "/auth/reset-password",
        json={"email": email, "code": code, "new_password": password},
    )


def login(client, email, password):
    return client.post("/auth/login", json={"email": email, "password": password})


def stored_reset(user_id):
    """The user's pending reset row, straight from the database (or None)."""
    with engine.connect() as connection:
        return connection.execute(
            text("SELECT code_hash, attempts FROM password_resets WHERE user_id = :id"),
            {"id": user_id},
        ).one_or_none()


def wrong_code(code):
    return "000000" if code != "000000" else "111111"


# ---- asking for a code


def test_asking_for_a_code_emails_six_digits(client, make_user, outbox):
    user = make_user(name="Ada Surfer")
    response = ask_for_code(client, user.email)
    assert response.status_code == 202
    assert len(outbox) == 1
    assert outbox[0].to == user.email
    assert outbox[0].name == "Ada Surfer"
    assert len(outbox[0].code) == 6 and outbox[0].code.isdigit()


def test_the_code_is_stored_hashed(client, make_user, outbox):
    user = make_user()
    ask_for_code(client, user.email)
    code_hash, attempts = stored_reset(user.id)
    assert code_hash != outbox[0].code
    assert code_hash.startswith("$argon2")
    assert attempts == 0


def test_unknown_email_gets_the_same_answer_and_no_email(client, make_user, outbox):
    user = make_user()
    known = ask_for_code(client, user.email)
    unknown = ask_for_code(client, "nobody@example.com")
    assert unknown.status_code == known.status_code == 202
    assert unknown.json() == known.json()
    assert [mail.to for mail in outbox] == [user.email]


def test_email_case_does_not_matter(client, make_user, outbox):
    user = make_user()
    assert ask_for_code(client, user.email.upper()).status_code == 202
    assert len(outbox) == 1
    assert reset(client, user.email.upper(), outbox[0].code).status_code == 204


def test_a_failing_email_does_not_change_the_answer(client, make_user, monkeypatch):
    user = make_user()

    def broken(*args):
        raise RuntimeError("the email service is down")

    monkeypatch.setattr("app.auth.router.send_password_reset_email", broken)
    assert ask_for_code(client, user.email).status_code == 202
    assert stored_reset(user.id) is not None


def test_a_new_request_replaces_the_old_code(client, make_user, outbox):
    user = make_user()
    ask_for_code(client, user.email)
    ask_for_code(client, user.email)
    first, second = outbox[0].code, outbox[1].code
    if first != second:  # a one-in-a-million repeat would make this check meaningless
        assert reset(client, user.email, first).status_code == 400
    assert reset(client, user.email, second).status_code == 204


def test_reset_requests_are_limited_per_email(client, make_user, outbox):
    user = make_user()
    for _ in range(3):
        assert ask_for_code(client, user.email).status_code == 202
    blocked = ask_for_code(client, user.email)
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == "Too many reset requests. Try again in 15 minutes."
    assert 0 < int(blocked.headers["Retry-After"]) <= 15 * 60
    assert len(outbox) == 3


def test_unknown_emails_are_limited_the_same_way(client, outbox):
    # If only real accounts were limited, the limit would reveal which exist.
    for _ in range(3):
        assert ask_for_code(client, "nobody@example.com").status_code == 202
    assert ask_for_code(client, "nobody@example.com").status_code == 429


def test_one_address_asking_for_many_emails_is_limited(client, outbox):
    for number in range(20):
        assert ask_for_code(client, f"person{number}@example.com").status_code == 202
    assert ask_for_code(client, "another@example.com").status_code == 429


def test_a_bad_email_is_rejected(client):
    assert client.post("/auth/forgot-password", json={"email": "not-an-email"}).status_code == 422


# ---- using the code


def test_the_right_code_sets_the_new_password(client, make_user, outbox):
    user = make_user()
    ask_for_code(client, user.email)
    assert reset(client, user.email, outbox[0].code).status_code == 204
    assert login(client, user.email, NEW_PASSWORD).status_code == 200
    assert login(client, user.email, user.password).status_code == 401
    assert stored_reset(user.id) is None


def test_a_code_works_only_once(client, make_user, outbox):
    user = make_user()
    ask_for_code(client, user.email)
    code = outbox[0].code
    assert reset(client, user.email, code).status_code == 204
    again = reset(client, user.email, code, password="An0ther-secret!")
    assert again.status_code == 400
    assert login(client, user.email, NEW_PASSWORD).status_code == 200


def test_a_wrong_code_changes_nothing(client, make_user, outbox):
    user = make_user()
    ask_for_code(client, user.email)
    response = reset(client, user.email, wrong_code(outbox[0].code))
    assert response.status_code == 400
    assert response.json()["detail"] == INVALID_CODE
    assert login(client, user.email, user.password).status_code == 200
    assert stored_reset(user.id).attempts == 1


def test_five_wrong_guesses_kill_the_code(client, make_user, outbox):
    user = make_user()
    ask_for_code(client, user.email)
    code = outbox[0].code
    for _ in range(5):
        assert reset(client, user.email, wrong_code(code)).status_code == 400
    assert stored_reset(user.id) is None
    # Even the right code is now useless: they have to ask for a new one.
    assert reset(client, user.email, code).status_code == 400
    assert login(client, user.email, user.password).status_code == 200


def test_four_wrong_guesses_still_leave_the_code_alive(client, make_user, outbox):
    user = make_user()
    ask_for_code(client, user.email)
    code = outbox[0].code
    for _ in range(4):
        reset(client, user.email, wrong_code(code))
    assert reset(client, user.email, code).status_code == 204


def test_an_expired_code_is_refused(client, make_user, outbox):
    user = make_user()
    ask_for_code(client, user.email)
    with engine.begin() as connection:
        connection.execute(
            text("UPDATE password_resets SET expires_at = now() - interval '1 minute'")
        )
    response = reset(client, user.email, outbox[0].code)
    assert response.status_code == 400
    assert response.json()["detail"] == INVALID_CODE
    assert login(client, user.email, user.password).status_code == 200


def test_unknown_email_and_wrong_code_look_the_same(client, make_user, outbox):
    user = make_user()
    ask_for_code(client, user.email)
    wrong = reset(client, user.email, wrong_code(outbox[0].code))
    unknown = reset(client, "nobody@example.com", "123456")
    no_request_yet = reset(client, make_user().email, "123456")
    assert wrong.status_code == unknown.status_code == no_request_yet.status_code == 400
    assert wrong.json() == unknown.json() == no_request_yet.json()


def test_a_weak_new_password_is_rejected_and_the_code_survives(client, make_user, outbox):
    user = make_user()
    ask_for_code(client, user.email)
    code = outbox[0].code
    assert reset(client, user.email, code, password="weak").status_code == 422
    assert stored_reset(user.id).attempts == 0
    assert reset(client, user.email, code).status_code == 204


@pytest.mark.parametrize("code", ["12345", "1234567", "abcdef", "12 456", ""])
def test_a_code_that_is_not_six_digits_is_rejected(client, make_user, outbox, code):
    user = make_user()
    ask_for_code(client, user.email)
    assert reset(client, user.email, code).status_code == 422
    assert stored_reset(user.id).attempts == 0


def test_resetting_lifts_a_failed_login_lock(client, make_user, outbox):
    user = make_user()
    for _ in range(5):
        login(client, user.email, "Wr0ng-password!")
    assert login(client, user.email, user.password).status_code == 429
    ask_for_code(client, user.email)
    assert reset(client, user.email, outbox[0].code).status_code == 204
    assert login(client, user.email, NEW_PASSWORD).status_code == 200


def test_resetting_one_account_leaves_the_others_alone(client, make_user, outbox):
    first = make_user()
    second = make_user()
    ask_for_code(client, first.email)
    reset(client, first.email, outbox[0].code)
    assert login(client, second.email, second.password).status_code == 200


def test_deleting_an_account_removes_its_pending_code(client, make_user, outbox):
    user = make_user()
    ask_for_code(client, user.email)
    assert stored_reset(user.id) is not None
    deleted = client.post(
        "/users/me/delete", json={"current_password": user.password}, headers=user.headers
    )
    assert deleted.status_code == 204
    assert stored_reset(user.id) is None