from fastapi import Depends

from app.api.dependencies.auth import get_current_active_user
from app.constants.enums import UserRole
from app.exceptions.auth import PermissionDeniedException
from app.models.user import User


def get_current_admin(
    current_user: User = Depends(get_current_active_user),
) -> User:

    if current_user.role != UserRole.ADMIN:
        raise PermissionDeniedException()

    return current_user