# app/schemas.py
# The API contract. Pydantic checks incoming JSON against these shapes
# automatically; bad input gets a 422 before any of our code runs.

from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class SignupRequest(BaseModel):
    email: EmailStr
    # min_length rejects weak passwords. max_length stops someone sending a
    # huge "password" to burn CPU while it gets hashed.
    password: str = Field(min_length=8, max_length=128)


class AuthResponse(BaseModel):
    user_id: UUID
    email: str
    access_token: str
    token_type: str = "bearer"