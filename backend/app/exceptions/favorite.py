from app.constants.messages import FavoriteMessage
from app.exceptions.base import AppException


class FavoriteAlreadyExistsException(AppException):

    def __init__(self):
        super().__init__(
            message=FavoriteMessage.ALREADY_EXISTS,
            status_code=409,
        )


class FavoriteNotFoundException(AppException):

    def __init__(self):
        super().__init__(
            message=FavoriteMessage.NOT_FOUND,
            status_code=404,
        )