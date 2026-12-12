from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..auth.dependencies import get_current_user
from ..database import get_db
from ..models import Profile, User
from .recommend import recommend
from .schemas import GearRecommendation

router = APIRouter(prefix="/gear", tags=["gear"])


@router.get("/recommendation", response_model=GearRecommendation)
def get_recommendation(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GearRecommendation:
    profile = db.get(Profile, user.id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Complete your profile to get gear recommendations.",
        )

    return GearRecommendation(
        skill=profile.skill,
        options=recommend(profile.height_cm, profile.weight_kg, profile.skill),
    )