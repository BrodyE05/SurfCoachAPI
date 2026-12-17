"""Shapes of lesson content and of the lesson API responses."""

import uuid
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ..spots.schemas import SkillLevel

Topic = Literal["getting-started", "in-the-water", "waves-and-safety", "gear-care"]
PageKind = Literal["text", "video", "mistakes"]
HowCompleted = Literal["read", "skipped"]
Text = Annotated[str, Field(min_length=1)]

# A normal video or a Short, on the plain YouTube address.
YOUTUBE_URL = r"^https://www\.youtube\.com/(watch\?v=|shorts/)[A-Za-z0-9_-]{11}$"


class Content(BaseModel):
    # A misspelled key in the seed data is an error, not silently dropped.
    model_config = ConfigDict(extra="forbid")


class ParagraphBlock(Content):
    type: Literal["paragraph"]
    text: Text


class BulletsBlock(Content):
    type: Literal["bullets"]
    items: list[Text] = Field(min_length=1)


class TipBlock(Content):
    type: Literal["tip"]
    text: Text


class WarningBlock(Content):
    type: Literal["warning"]
    text: Text


Block = Annotated[
    ParagraphBlock | BulletsBlock | TipBlock | WarningBlock,
    Field(discriminator="type"),
]


class Video(Content):
    title: Text
    url: str = Field(pattern=YOUTUBE_URL)
    # The "what to watch for" line on the video card.
    note: Text


class PageContent(Content):
    kind: PageKind
    title: str = Field(min_length=1, max_length=120)
    blocks: list[Block] = Field(min_length=1)
    videos: list[Video] = []

    @model_validator(mode="after")
    def videos_match_kind(self) -> "PageContent":
        if self.kind == "video" and not self.videos:
            raise ValueError("a video page needs at least one video")
        if self.kind != "video" and self.videos:
            raise ValueError("only video pages can have videos")
        return self


class LessonContent(Content):
    slug: str = Field(max_length=60, pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    topic: Topic
    title: str = Field(min_length=1, max_length=100)
    summary: Text
    skill_level: SkillLevel
    read_minutes: int = Field(gt=0)
    # Shown on the recap page, which the app adds after the last page.
    key_points: list[Text] = Field(min_length=1)
    sort_order: int
    pages: list[PageContent] = Field(min_length=1)


# ------------------------------------------------------------- API responses


class PageOut(PageContent):
    # from_attributes lets us build this from a LessonPage database object.
    model_config = ConfigDict(from_attributes=True)

    position: int


class LessonSummary(BaseModel):
    """One row in the Learn list, with this user's lock and progress."""

    id: uuid.UUID
    slug: str
    topic: Topic
    title: str
    summary: str
    skill_level: SkillLevel
    read_minutes: int
    locked: bool
    # True for an unfinished lesson below the user's level.
    can_skip: bool
    how_completed: HowCompleted | None


class LessonDetail(LessonSummary):
    key_points: list[str]
    pages: list[PageOut]


class ProgressOut(BaseModel):
    skill_level: SkillLevel
    # Lessons at or below the user's level, and how many of those are done.
    required: int
    completed: int
    coach_unlocked: bool
