from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..auth.dependencies import get_current_user
from ..auth.security import hash_password, verify_password
from ..database import get_db
from ..models import User
from .schemas import AccountDelete, EmailChange, PasswordChange, UserOut, UserUpdate

router = APIRouter(prefix="/users/me", tags=["users"])


@router.get("", response_model=UserOut)
def read_me(user: User = Depends(get_current_user)) -> User:
    return user


@router.patch("", response_model=UserOut)
def update_me(
    body: UserUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    # FastAPI reuses one get_db session per request, so `user` (loaded by
    # get_current_user) belongs to this same session and can be saved directly.
    user.name = body.name
    db.commit()
    db.refresh(user)
    return user


@router.post("/email", response_model=UserOut)
def change_email(
    body: EmailChange,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    if not verify_password(body.current_password, user.hashed_password):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Current password is incorrect")

    email = body.email.lower()
    if email == user.email:
        return user

    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(
            status.HTTP_409_CONFLICT, "An account with that email already exists"
        )

    user.email = email
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "An account with that email already exists"
        )

    db.refresh(user)
    return user


@router.post("/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    body: PasswordChange,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    if not verify_password(body.current_password, user.hashed_password):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Current password is incorrect")

    if verify_password(body.new_password, user.hashed_password):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Choose a password different from your current one",
        )

    user.hashed_password = hash_password(body.new_password)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/delete", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    body: AccountDelete,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    # 403, not 401: a 401 would make the app think the login expired.
    if not verify_password(body.current_password, user.hashed_password):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Current password is incorrect")

    # The profile and lesson progress rows go with the user, because their
    # foreign keys are ON DELETE CASCADE in the database.
    db.delete(user)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)