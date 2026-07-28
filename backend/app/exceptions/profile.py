from fastapi import status

from app.constants.messages import ProfileMessage
from app.exceptions.base import AppException


class ProfileNotFoundException(AppException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            message=ProfileMessage.PROFILE_NOT_FOUND,
        )


class AvatarNotFoundException(AppException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            message=ProfileMessage.AVATAR_NOT_FOUND,
        )