# app/auth/dependencies.py
# Reusable "who is calling?" check for protected routes.

from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from .security import decode_access_token

# Reads the "Authorization: Bearer <token>" header. It also adds an
# Authorize button to the /docs page so you can test protected routes.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    # One identical error for every failure, so callers learn nothing extra.
    unauthorized = HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if creds is None:
        raise unauthorized

    sub = decode_access_token(creds.credentials)
    if sub is None:
        raise unauthorized

    try:
        user_id = UUID(sub)
    except ValueError:
        raise unauthorized

    # The token could be valid for a user that was deleted since.
    user = db.get(User, user_id)
    if user is None:
        raise unauthorized
    return user