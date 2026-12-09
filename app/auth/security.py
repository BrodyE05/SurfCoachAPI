# app/security.py
# Password hashing and token creation. Kept out of the routes so the crypto
# decisions live in exactly one place.

import os
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher

# Secret used to sign tokens. Anyone who knows it can forge logins, so in
# production it comes from an environment variable. The fallback is for local
# development only.
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me-dev-only-change-me")
ALGORITHM = "HS256"
TOKEN_LIFETIME = timedelta(days=7)

_hasher = PasswordHasher()  # argon2id with sensible defaults


def hash_password(password: str) -> str:
    # The salt is generated automatically and stored inside the returned string.
    return _hasher.hash(password)


def create_access_token(user_id: str) -> str:
    # "sub" (subject) is the standard JWT claim for "who is this token for".
    payload = {"sub": user_id, "exp": datetime.now(timezone.utc) + TOKEN_LIFETIME}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)