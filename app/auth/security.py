# app/security.py
# Password hashing and token creation. Kept out of the routes so the crypto
# decisions live in exactly one place.

import os
from collections.abc import Mapping
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

# Used only on your own computer, when no SECRET_KEY is set.
DEV_SECRET_KEY = "dev-only-change-me-dev-only-change-me"
MIN_SECRET_KEY_LENGTH = 32


def load_secret_key(environ: Mapping[str, str] = os.environ) -> str:
    """The secret that signs logins. Anyone who knows it can forge a login.

    On your own computer it falls back to a built-in key so nothing needs
    setting up. A real server sets APP_ENV (anything but "development"), and
    then the app refuses to start unless SECRET_KEY is a long, private value.
    """
    key = environ.get("SECRET_KEY")
    app_env = environ.get("APP_ENV", "development").strip().lower()

    if app_env == "development":
        return key or DEV_SECRET_KEY

    if not key or key == DEV_SECRET_KEY or len(key) < MIN_SECRET_KEY_LENGTH:
        raise RuntimeError(
            f"SECRET_KEY must be set to a private random value of at least "
            f"{MIN_SECRET_KEY_LENGTH} characters when APP_ENV is '{app_env}'. "
            'Make one with: python -c "import secrets; print(secrets.token_urlsafe(48))"'
        )
    return key


SECRET_KEY = load_secret_key()
ALGORITHM = "HS256"
TOKEN_LIFETIME = timedelta(days=7)

_hasher = PasswordHasher()  # argon2id with sensible defaults


def hash_password(password: str) -> str:
    # The salt is generated automatically and stored inside the returned string.
    return _hasher.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    # argon2 re-hashes the attempt using the salt stored inside `hashed` and
    # compares. A wrong password raises, so we turn that into False.
    try:
        return _hasher.verify(hashed, password)
    except VerifyMismatchError:
        return False

# A real hash of a throwaway password. Login checks against it when the email
# doesn't exist, so "no such user" takes as long as "wrong password" and
# timing can't reveal which emails have accounts.
DUMMY_HASH = _hasher.hash("not-a-real-password")


def create_access_token(user_id: str) -> str:
    # "sub" (subject) is the standard JWT claim for "who is this token for".
    payload = {"sub": user_id, "exp": datetime.now(timezone.utc) + TOKEN_LIFETIME}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
#This is used to decode the access token to get the user id.
def decode_access_token(token: str) -> str | None:
    # Returns the user id stored in the token, or None if the token is
    # expired, tampered with, or malformed. All three are "not logged in".
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        return None
    return payload.get("sub")