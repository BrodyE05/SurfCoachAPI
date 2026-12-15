from fastapi import APIRouter, Depends

from ..auth.dependencies import get_current_user
from ..models import User
from .schemas import UserOut

router = APIRouter(prefix="/users/me", tags=["users"])


@router.get("", response_model=UserOut)
def read_me(user: User = Depends(get_current_user)) -> User:
    return user