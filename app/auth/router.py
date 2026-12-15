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
from .schemas import AuthResponse, LoginRequest, SignupRequest
from .security import DUMMY_HASH, create_access_token, hash_password, verify_password

# prefix="/auth" means every route below is served under /auth/...
router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def signup(body: SignupRequest, db: Session = Depends(get_db)):
    # Emails are case-insensitive in practice, so store them lowercased.
    email = body.email.lower()

    # Friendly pre-check for the normal case...
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with that email already exists")

    user = User(email=email, hashed_password=hash_password(body.password), name=body.name)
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

@router.post("/login", response_model=AuthResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    email = body.email.lower()
    user = db.scalar(select(User).where(User.email == email))

    if user is None:
        # Burn the same time as a real check (see DUMMY_HASH), then fail.
        verify_password(body.password, DUMMY_HASH)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")

    if not verify_password(body.password, user.hashed_password):
        # Same message as above on purpose: never reveal which part was wrong.
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")

    return AuthResponse(
        user_id=user.id,
        email=user.email,
        access_token=create_access_token(str(user.id)),
    )