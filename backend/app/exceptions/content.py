from starlette.status import HTTP_404_NOT_FOUND

from app.constants.messages import ContentMessage
from app.exceptions.base import AppException


class ContentNotFoundException(AppException):

    def __init__(self):
        super().__init__(
            message=ContentMessage.NOT_FOUND,
            status_code=HTTP_404_NOT_FOUND,
        )