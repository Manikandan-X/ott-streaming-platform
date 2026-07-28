from starlette.status import (
    HTTP_400_BAD_REQUEST,
    HTTP_404_NOT_FOUND,
)

from app.constants.messages import ApiKeyMessage
from app.exceptions.base import AppException


class ApiKeyAlreadyExistsException(AppException):

    def __init__(self):
        super().__init__(
            message=ApiKeyMessage.ALREADY_EXISTS,
            status_code=HTTP_400_BAD_REQUEST,
        )


class ApiKeyNotFoundException(AppException):

    def __init__(self):
        super().__init__(
            message=ApiKeyMessage.INVALID,
            status_code=HTTP_404_NOT_FOUND,
        )