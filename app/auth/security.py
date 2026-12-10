# app/security.py
# Password hashing and token creation. Kept out of the routes so the crypto
# decisions live in exactly one place.

import os
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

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