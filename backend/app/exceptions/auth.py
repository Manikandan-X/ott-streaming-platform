from starlette.status import (
    HTTP_400_BAD_REQUEST,
    HTTP_401_UNAUTHORIZED,
    HTTP_403_FORBIDDEN,
)

from app.constants.messages import AuthMessage
from app.exceptions.base import AppException


class EmailAlreadyExistsException(AppException):

    def __init__(self):
        super().__init__(
            message=AuthMessage.EMAIL_ALREADY_EXISTS,
            status_code=HTTP_400_BAD_REQUEST,
        )


class InvalidCredentialsException(AppException):

    def __init__(self):
        super().__init__(
            message=AuthMessage.INVALID_CREDENTIALS,
            status_code=HTTP_401_UNAUTHORIZED,
        )


class UserInactiveException(AppException):

    def __init__(self):
        super().__init__(
            message=AuthMessage.USER_INACTIVE,
            status_code=HTTP_403_FORBIDDEN,
        )
        
class CurrentPasswordIncorrectException(AppException):

    def __init__(self):
        super().__init__(
            message=AuthMessage.CURRENT_PASSWORD_INCORRECT,
            status_code=HTTP_400_BAD_REQUEST,
        )


class NewPasswordSameException(AppException):

    def __init__(self):
        super().__init__(
            message=AuthMessage.NEW_PASSWORD_SAME,
            status_code=HTTP_400_BAD_REQUEST,
        )
        
class PermissionDeniedException(AppException):

    def __init__(self):
        super().__init__(
            message=AuthMessage.PERMISSION_DENIED,
            status_code=HTTP_403_FORBIDDEN,
        )