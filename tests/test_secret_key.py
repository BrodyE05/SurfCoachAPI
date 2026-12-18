"""The SECRET_KEY safety check, with made-up environments (no database)."""

import pytest

from app.auth.security import DEV_SECRET_KEY, load_secret_key

GOOD_KEY = "k" * 32


def test_development_without_a_key_uses_the_built_in_one():
    assert load_secret_key({}) == DEV_SECRET_KEY
    assert load_secret_key({"APP_ENV": "development"}) == DEV_SECRET_KEY


def test_development_accepts_any_key_you_set():
    assert load_secret_key({"SECRET_KEY": "short"}) == "short"


def test_production_accepts_a_long_key():
    assert load_secret_key({"APP_ENV": "production", "SECRET_KEY": GOOD_KEY}) == GOOD_KEY


@pytest.mark.parametrize(
    "secret",
    [None, "", "k" * 31, DEV_SECRET_KEY],
    ids=["missing", "empty", "too-short", "the-dev-key"],
)
def test_production_refuses_a_weak_or_missing_key(secret):
    environ = {"APP_ENV": "production"}
    if secret is not None:
        environ["SECRET_KEY"] = secret
    with pytest.raises(RuntimeError, match="at least 32 characters"):
        load_secret_key(environ)


def test_a_misspelled_environment_name_is_still_strict():
    # "prod" is not "development", so the dev key must not slip through.
    with pytest.raises(RuntimeError):
        load_secret_key({"APP_ENV": "prod"})


def test_the_error_says_how_to_make_a_key():
    with pytest.raises(RuntimeError, match="token_urlsafe"):
        load_secret_key({"APP_ENV": "production"})


def test_environment_name_ignores_case_and_spaces():
    assert load_secret_key({"APP_ENV": " Development "}) == DEV_SECRET_KEY