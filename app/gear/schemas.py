from pydantic import BaseModel


class BoardRec(BaseModel):
    type: str
    length_in: tuple[int, int]      # min, max in inches; the app formats it as feet and inches
    volume_l: tuple[float, float]   # min, max liters
    why: str


class FinRec(BaseModel):
    key: str        # e.g. "two_plus_one"; lets the app show a picture later without an API change
    setup: str
    why: str


class LeashRec(BaseModel):
    length_ft: int
    cord: str       # "standard" or "comp"
    why: str


class GearOption(BaseModel):
    id: str
    board: BoardRec
    fins: FinRec
    leash: LeashRec


class GearRecommendation(BaseModel):
    skill: str
    options: list[GearOption]