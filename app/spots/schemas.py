import uuid
from typing import Literal

from pydantic import BaseModel

SkillLevel = Literal["beginner", "intermediate", "expert"]


class SpotOut(BaseModel):
    id: uuid.UUID
    slug: str
    name: str
    city: str
    break_type: str
    skill_level: SkillLevel
    description: str
    hazards: str
    parking: str
    # The app uses these to place map pins. They are never shown to the user.
    latitude: float
    longitude: float
    # Straight-line distance from the lat/lng the app sent.
    distance_miles: float
