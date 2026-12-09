# app/auth/router.py
# HTTP layer for accounts. Signup flow:
#   validate (schema) -> check duplicate -> hash -> save -> issue token

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from .schemas import AuthResponse, SignupRequest
from .security import create_access_token, hash_password

# prefix="/auth" means every route below is served under /auth/...
router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def signup(body: SignupRequest, db: Session = Depends(get_db)):
    # Emails are case-insensitive in practice, so store them lowercased.
    email = body.email.lower()

    # Friendly pre-check for the normal case...
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with that email already exists")

    user = User(email=email, hashed_password=hash_password(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # ...and the real guarantee: if two signups slip past the pre-check at
        # the same moment, the database's unique constraint lets only one win.
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with that email already exists")

    return AuthResponse(
        user_id=user.id,
        email=user.email,
        access_token=create_access_token(str(user.id)),
    )