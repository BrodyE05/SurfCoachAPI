"""Checks the lesson seed data against the approved outline. No database needed."""

import pytest
from pydantic import ValidationError

from app.lessons.schemas import PageContent
from app.lessons.seed import load_content

T, V, M = "text", "video", "mistakes"

# slug: (topic, level, read minutes, page kinds, YouTube ids), in outline order.
OUTLINE = {
    "choosing-your-first-board": (
        "getting-started", "beginner", 6, [T, V, V, M],
        "FWtdjKbFqaU Xgw8Wi2aIe4 Dfzev9WktSU GwUXJIX1wXM",
    ),
    "reading-the-beach": (
        "getting-started", "beginner", 5, [T, T, T, V, M],
        "cSD1U-diprk A3VXnVCe4jU Cz-VZ-lTkJw",
    ),
    "paddling": (
        "getting-started", "beginner", 5, [T, V, V, M],
        "pOYhIflR8ms bHyGBTTgdpg VVUI2npmMuY",
    ),
    "the-pop-up": (
        "getting-started", "beginner", 6, [T, V, T, M],
        "zfuwLErA4vo 2XOIFuBhz2U 17IcozvuqWo 7bUHWccn7vs",
    ),
    "surf-etiquette": (
        "in-the-water", "beginner", 7, [T, T, T, V, M],
        "svheX7uVdp4 fMKRhEeX-rI eYV9l38Jf1g",
    ),
    "getting-past-the-whitewater": (
        "in-the-water", "beginner", 5, [T, V, T, M],
        "Ez9TbXFS2yk 4sueyMK_C7M N9J1CnQaSy8",
    ),
    "catching-your-first-wave": (
        "in-the-water", "beginner", 6, [T, V, T, M],
        "20G5R-bzvV0 gKi62vTGVzY cPHHjp59NPg",
    ),
    "catching-green-waves": (
        "in-the-water", "intermediate", 8, [T, T, T, V, M],
        "NcId9_Cjrdw Cb-OCVmCnew m-iL-ZD_TJc R6MwCVa4hrg 11VpiZO-zZQ",
    ),
    "basic-turns": (
        "in-the-water", "intermediate", 7, [T, T, T, V, M],
        "IQ2yles0GW8 TV30Mjy9Xx0 BVPkWeoXqas jgb46TbmNWE",
    ),
    "rip-currents": (
        "waves-and-safety", "beginner", 6, [T, T, T, V, M],
        "woxysERCh5E lofVgAzut6w xqVJA_QkIOw",
    ),
    "reading-waves-and-the-lineup": (
        "waves-and-safety", "beginner", 6, [T, V, T, M],
        "MYP6glYcAPs V_zkno4DWc8 X3PDQCMvIWY Zftjj9GV4kM",
    ),
    "falling-safely": (
        "waves-and-safety", "beginner", 4, [T, V, M],
        "u6uCqWhQc_g 1Iw12k4z8RU A3VXnVCe4jU",
    ),
    "setting-up-your-board": (
        "gear-care", "beginner", 6, [T, T, T, V, M],
        "PdaIZ5etvmY 2bwSK4EEcVI tsm-fm3U1Vw oZwFo093RKk",
    ),
    "wetsuits": (
        "gear-care", "beginner", 5, [T, T, V, T],
        "WnUf-mbRhKc c1kYmK4ouWQ 4ywbYp9OfkQ",
    ),
}

LESSONS = {lesson.slug: lesson for lesson in load_content()}


def video_id(url: str) -> str:
    return url.rsplit("=", 1)[-1].rsplit("/", 1)[-1]


def test_all_lessons_present_in_outline_order():
    ordered = sorted(LESSONS.values(), key=lambda lesson: lesson.sort_order)
    assert [lesson.slug for lesson in ordered] == list(OUTLINE)
    assert [lesson.sort_order for lesson in ordered] == list(range(1, 15))


@pytest.mark.parametrize("slug", OUTLINE)
def test_lesson_matches_outline(slug):
    topic, level, minutes, kinds, ids = OUTLINE[slug]
    lesson = LESSONS[slug]
    assert lesson.topic == topic
    assert lesson.skill_level == level
    assert lesson.read_minutes == minutes
    assert [page.kind for page in lesson.pages] == kinds
    used = [video_id(v.url) for page in lesson.pages for v in page.videos]
    assert sorted(used) == sorted(ids.split())


def make_page(kind: str, url: str | None = None) -> dict:
    videos = [{"title": "t", "url": url, "note": "n"}] if url else []
    blocks = [{"type": "paragraph", "text": "x"}]
    return {"kind": kind, "title": "x", "blocks": blocks, "videos": videos}


GOOD_URL = "https://www.youtube.com/watch?v=FWtdjKbFqaU"


def test_video_page_needs_a_video():
    with pytest.raises(ValidationError):
        PageContent.model_validate(make_page("video"))


@pytest.mark.parametrize("kind", ["text", "mistakes"])
def test_other_pages_reject_videos(kind):
    with pytest.raises(ValidationError):
        PageContent.model_validate(make_page(kind, GOOD_URL))


@pytest.mark.parametrize(
    "url",
    [
        "http://www.youtube.com/watch?v=FWtdjKbFqaU",
        "https://youtu.be/FWtdjKbFqaU",
        "https://www.youtube.com/watch?v=short",
        "https://www.youtube.com/watch?v=FWtdjKbFqaU&t=10s",
        "https://example.com/watch?v=FWtdjKbFqaU",
    ],
)
def test_rejects_other_url_formats(url):
    with pytest.raises(ValidationError):
        PageContent.model_validate(make_page("video", url))
