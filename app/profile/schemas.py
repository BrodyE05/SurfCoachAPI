# app/profile/schemas.py
# The shape and valid ranges of profile data. Matches the CHECK constraints in
# the database, so bad input gets a clear 422 and never reaches Postgres.

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ProfileIn(BaseModel):
    #taken in from onboarding
    height_cm: int = Field(ge=100, le=250)
    weight_kg: float = Field(ge=30, le=250)
    skill: Literal["beginner", "intermediate", "expert"]
    region: str = Field(min_length=1, max_length=100)


class ProfileOut(ProfileIn):
    # from_attributes lets us return a Profile database object directly.
    model_config = ConfigDict(from_attributes=True)