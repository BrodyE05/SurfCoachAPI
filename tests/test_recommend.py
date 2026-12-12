import pytest

from app.gear.recommend import recommend

SKILLS = ["beginner", "intermediate", "expert"]


def test_example_beginner():
    options = recommend(height_cm=178, weight_kg=72.5, skill="beginner")
    first = options[0]

    assert first.id == "soft_top_longboard"
    assert first.board.length_in == (96, 108)
    assert first.board.volume_l[0] == pytest.approx(65.3, abs=0.1)
    assert first.board.volume_l[1] == pytest.approx(76.1, abs=0.1)
    assert first.leash.length_ft == 9
    assert first.fins.key == "two_plus_one"


@pytest.mark.parametrize("skill", SKILLS)
def test_three_options_with_valid_ranges(skill):
    options = recommend(height_cm=175, weight_kg=70, skill=skill)

    assert len(options) == 3
    for o in options:
        assert o.board.length_in[0] <= o.board.length_in[1]
        assert o.board.volume_l[0] < o.board.volume_l[1]
        assert 6 <= o.leash.length_ft <= 10


def test_beginner_boards_are_never_short():
    for height_cm in range(100, 251, 5):
        for o in recommend(height_cm=height_cm, weight_kg=70, skill="beginner"):
            assert o.board.length_in[0] >= 84


def test_more_weight_means_more_volume():
    light = recommend(height_cm=175, weight_kg=60, skill="beginner")[0]
    heavy = recommend(height_cm=175, weight_kg=90, skill="beginner")[0]

    assert heavy.board.volume_l[0] > light.board.volume_l[0]
    assert heavy.board.volume_l[1] > light.board.volume_l[1]


def test_beginner_has_more_volume_than_intermediate_than_expert():
    beginner = recommend(175, 70, "beginner")[0].board.volume_l[0]
    intermediate = recommend(175, 70, "intermediate")[0].board.volume_l[0]
    expert = recommend(175, 70, "expert")[0].board.volume_l[0]

    assert beginner > intermediate > expert


def test_unknown_skill_raises():
    with pytest.raises(ValueError):
        recommend(height_cm=175, weight_kg=70, skill="pro")