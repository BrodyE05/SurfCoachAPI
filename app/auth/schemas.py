# app/schemas.py
# The API contract. Pydantic checks incoming JSON against these shapes
# automatically; bad input gets a 422 before any of our code runs.

import re
import string
from uuid import UUID

from typing import Annotated
from pydantic import AfterValidator, BaseModel, EmailStr, Field, StringConstraints

# The user's name, for display purposes.
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]


def _password_strength(value: str) -> str:
    if not re.search(r"[A-Z]", value):
        raise ValueError("Password needs at least one uppercase letter")
    if not re.search(r"[a-z]", value):
        raise ValueError("Password needs at least one lowercase letter")
    if not re.search(r"[0-9]", value):
        raise ValueError("Password needs at least one digit")
    if not any(character in string.punctuation for character in value):
        raise ValueError("Password needs at least one symbol")
    return value


Password = Annotated[str, Field(min_length=8, max_length=128), AfterValidator(_password_strength)]


class SignupRequest(BaseModel):
    email: EmailStr
    # min_length rejects weak passwords. max_length stops someone sending a
    # huge "password" to burn CPU while it gets hashed.
    password: Password
    name: Name

class LoginRequest(BaseModel):
    email: EmailStr
    # No 8-character minimum here: signup enforces strength, login only
    # checks whether the password matches.
    password: str = Field(min_length=1, max_length=128)


class AuthResponse(BaseModel):
    user_id: UUID
    email: str
    access_token: str
    token_type: str = "bearer"
