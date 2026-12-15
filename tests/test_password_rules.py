import pytest
from pydantic import ValidationError

from app.auth.schemas import LoginRequest, SignupRequest
from app.users.schemas import PasswordChange

STRONG = "Sup3r-secret!"


def test_strong_password_accepted():
    body = SignupRequest(email="ada@example.com", password=STRONG, name="Ada")
    assert body.password == STRONG


@pytest.mark.parametrize(
    "password",
    [
        "Ab1!xyz",
        "sup3r-secret!",
        "SUP3R-SECRET!",
        "Super-secret!",
        "Sup3rsecret",
        "Aa1!" + ("b" * 125),
    ],
)
def test_weak_passwords_rejected(password):
    with pytest.raises(ValidationError):
        SignupRequest(email="ada@example.com", password=password, name="Ada")


def test_password_change_enforces_strength():
    with pytest.raises(ValidationError):
        PasswordChange(current_password="old", new_password="sup3r-secret!")

    changed = PasswordChange(current_password="old", new_password=STRONG)
    assert changed.new_password == STRONG


def test_login_accepts_weak_password():
    body = LoginRequest(email="ada@example.com", password="weak")
    assert body.password == "weak"
