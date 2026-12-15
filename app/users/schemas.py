from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr

from ..auth.schemas import Name


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    name: str


class UserUpdate(BaseModel):
    name: Name