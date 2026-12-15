# app/profile/schemas.py
# The shape and valid ranges of profile data. Matches the CHECK constraints in
# the database, so bad input gets a clear 422 and never reaches Postgres.

from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from ..regions import REGION_NAMES


class ProfileBase(BaseModel):
    #taken in from onboarding
    height_cm: int = Field(ge=100, le=250)
    weight_kg: float = Field(ge=30, le=250)
    skill: Literal["beginner", "intermediate", "expert"]


def _covered_region(value: str) -> str:
    if value not in REGION_NAMES:
        raise ValueError("Choose a supported region: " + ", ".join(REGION_NAMES))
    return value


CoveredRegion = Annotated[str, AfterValidator(_covered_region)]


class ProfileIn(ProfileBase):
    region: CoveredRegion


class ProfileOut(ProfileBase):
    # from_attributes lets us return a Profile database object directly.
    # region is a plain string so a row saved before the list existed,
    # like "Oceanside, CA", can still be read.
    model_config = ConfigDict(from_attributes=True)

    region: str
