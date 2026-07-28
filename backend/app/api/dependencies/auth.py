from jose import JWTError
from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token, oauth2_scheme
from app.exceptions.auth import InvalidCredentialsException
from app.models.user import User
from app.repositories.user_repository import user_repository
from app.schemas.user import TokenPayload
from app.exceptions.auth import (
    InvalidCredentialsException,
    UserInactiveException,
)

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:

    try:
        payload = TokenPayload(
            **decode_access_token(token)
        )

    except (JWTError, ValueError):
        raise InvalidCredentialsException()

    user = user_repository.get_by_id(
        db,
        int(payload.sub),
    )

    if user is None:
        raise InvalidCredentialsException()

    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:

    if not current_user.is_active:
        raise UserInactiveException()

    return current_user