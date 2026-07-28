from app.constants.messages import WatchHistoryMessage
from app.exceptions.base import AppException


class WatchHistoryNotFoundException(AppException):

    def __init__(self):
        super().__init__(
            message=WatchHistoryMessage.NOT_FOUND,
            status_code=404,
        )


class WatchHistoryAlreadyExistsException(AppException):

    def __init__(self):
        super().__init__(
            message=WatchHistoryMessage.ALREADY_EXISTS,
            status_code=409,
        )