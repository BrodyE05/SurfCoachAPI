from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.profile.schemas import ProfileIn, ProfileOut

REJECTED = ["Oceanside, CA", "southern california", "socal", "Hawaii", ""]


def test_profile_in_accepts_southern_california():
    body = ProfileIn(
        height_cm=178,
        weight_kg=72.5,
        skill="beginner",
        region="Southern California",
    )
    assert body.region == "Southern California"


@pytest.mark.parametrize("region", REJECTED)
def test_profile_in_rejects_uncovered_region(region):
    with pytest.raises(ValidationError):
        ProfileIn(
            height_cm=178,
            weight_kg=72.5,
            skill="beginner",
            region=region,
        )


def test_profile_out_keeps_legacy_region():
    row = SimpleNamespace(
        height_cm=178,
        weight_kg=72.5,
        skill="beginner",
        region="Oceanside, CA",
    )
    out = ProfileOut.model_validate(row)
    assert out.region == "Oceanside, CA"
