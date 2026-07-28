from starlette.status import HTTP_404_NOT_FOUND

from app.constants.messages import UserMessage
from app.exceptions.base import AppException


class UserNotFoundException(AppException):

    def __init__(self):
        super().__init__(
            message=UserMessage.NOT_FOUND,
            status_code=HTTP_404_NOT_FOUND,
        )