from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from ..auth.schemas import Name, Password


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    name: str


class UserUpdate(BaseModel):
    name: Name


class EmailChange(BaseModel):
    email: EmailStr
    current_password: str = Field(min_length=1, max_length=128)


class PasswordChange(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: Password


class AccountDelete(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)