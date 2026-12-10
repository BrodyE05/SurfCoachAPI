# app/profile/router.py
# GET/PUT /users/me/profile. "me" means the user from the token. The id is
# never taken from the URL or the body, so nobody can read or edit someone
# else's profile.

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..auth.dependencies import get_current_user
from ..database import get_db
from ..models import Profile, User
from .schemas import ProfileIn, ProfileOut

router = APIRouter(prefix="/users/me/profile", tags=["profile"])


@router.get("", response_model=ProfileOut)
def get_profile(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.get(Profile, user.id)
    if profile is None:
        # The app uses this 404 to decide "send them to Onboarding".
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Profile not set up yet")
    return profile


@router.put("", response_model=ProfileOut)
def save_profile(
    body: ProfileIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Upsert: create the profile the first time, replace it afterwards.
    profile = db.get(Profile, user.id)
    if profile is None:
        profile = Profile(user_id=user.id)
        db.add(profile)

    profile.height_cm = body.height_cm
    profile.weight_kg = body.weight_kg
    profile.skill = body.skill
    profile.region = body.region

    db.commit()
    db.refresh(profile)
    return profile