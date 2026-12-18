# app/auth/router.py
# HTTP layer for accounts. Signup flow:
#   validate (schema) -> check duplicate -> hash -> save -> issue token

import logging
import math
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, Response, status
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import PasswordReset, User
from .emails import send_password_reset_email
from .rate_limit import (
    login_wait_seconds,
    record_login_failure,
    record_login_success,
    record_reset_request,
    reset_request_wait_seconds,
)
from .schemas import (
    AuthResponse,
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    ResetPasswordRequest,
    SignupRequest,
)
from .security import DUMMY_HASH, create_access_token, hash_password, verify_password

logger = logging.getLogger(__name__)

RESET_CODE_MINUTES = 15
MAX_CODE_ATTEMPTS = 5

# prefix="/auth" means every route below is served under /auth/...
router = APIRouter(prefix="/auth", tags=["auth"])


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _too_many(what: str, wait: int) -> HTTPException:
    """A 429 that says how long to wait, in words and in a Retry-After header."""
    minutes = math.ceil(wait / 60)
    unit = "minute" if minutes == 1 else "minutes"
    return HTTPException(
        status.HTTP_429_TOO_MANY_REQUESTS,
        f"{what} Try again in {minutes} {unit}.",
        headers={"Retry-After": str(wait)},
    )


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
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
    email = body.email.lower()
    ip = _client_ip(request)

    # Checked before the password on purpose: a locked login stays locked even
    # when the password is right, so guessing gains nothing.
    wait = login_wait_seconds(email, ip)
    if wait > 0:
        raise _too_many("Too many failed login attempts.", wait)

    user = db.scalar(select(User).where(User.email == email))

    if user is None:
        # Burn the same time as a real check (see DUMMY_HASH), then fail.
        verify_password(body.password, DUMMY_HASH)
        password_ok = False
    else:
        password_ok = verify_password(body.password, user.hashed_password)

    if user is None or not password_ok:
        # Unknown emails are counted too, so the lock never reveals which
        # accounts exist. Same message either way, for the same reason.
        record_login_failure(email, ip)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")

    record_login_success(email)
    return AuthResponse(
        user_id=user.id,
        email=user.email,
        access_token=create_access_token(str(user.id)),
    )


def _send_reset_email(to: str, name: str, code: str) -> None:
    # Runs after the response has gone out. If sending fails the user simply
    # asks again; the failure must not change what the API answered.
    try:
        send_password_reset_email(to, name, code, RESET_CODE_MINUTES)
    except Exception:
        logger.exception("Could not send the password reset email")


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def forgot_password(
    body: ForgotPasswordRequest,
    request: Request,
    background: BackgroundTasks,
    db: Session = Depends(get_db),
):
    email = body.email.lower()
    ip = _client_ip(request)

    wait = reset_request_wait_seconds(email, ip)
    if wait > 0:
        raise _too_many("Too many reset requests.", wait)
    record_reset_request(email, ip)

    code = f"{secrets.randbelow(1_000_000):06d}"
    # Hashed even when the email has no account, so both cases take as long.
    code_hash = hash_password(code)

    user = db.scalar(select(User).where(User.email == email))
    if user is not None:
        # One code per user: a new request replaces the old one.
        db.execute(delete(PasswordReset).where(PasswordReset.user_id == user.id))
        db.add(
            PasswordReset(
                user_id=user.id,
                code_hash=code_hash,
                expires_at=datetime.now(timezone.utc) + timedelta(minutes=RESET_CODE_MINUTES),
            )
        )
        try:
            db.commit()
        except IntegrityError:
            # Two requests at the very same moment: the other one won.
            db.rollback()
        else:
            # Sent after the response, so it answers just as fast either way.
            background.add_task(_send_reset_email, user.email, user.name, code)

    # The same answer whether or not the email has an account.
    return MessageResponse(message="If an account exists for that email, a code is on its way.")


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
def reset_password(body: ResetPasswordRequest, db: Session = Depends(get_db)):
    email = body.email.lower()
    # 400, not 401 or 403: the person is not logged in, and one message covers
    # every reason (no such email, wrong code, expired, too many guesses).
    invalid = HTTPException(status.HTTP_400_BAD_REQUEST, "That code is incorrect or has expired.")

    user = db.scalar(select(User).where(User.email == email))
    reset = db.get(PasswordReset, user.id) if user is not None else None

    if user is None or reset is None:
        verify_password(body.code, DUMMY_HASH)  # take as long as a real check
        raise invalid

    if reset.expires_at <= datetime.now(timezone.utc):
        db.delete(reset)
        db.commit()
        raise invalid

    if not verify_password(body.code, reset.code_hash):
        reset.attempts += 1
        if reset.attempts >= MAX_CODE_ATTEMPTS:
            db.delete(reset)  # too many guesses: this code is dead
        db.commit()
        raise invalid

    user.hashed_password = hash_password(body.new_password)
    db.delete(reset)
    db.commit()
    # They proved they own the email, so lift any failed-login lock too.
    record_login_success(email)
    return Response(status_code=status.HTTP_204_NO_CONTENT)