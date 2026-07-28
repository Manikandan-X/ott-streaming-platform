from app.constants.messages import StreamingMessage
from app.exceptions.base import AppException


class ContentFileNotFoundException(AppException):

    def __init__(self):
        super().__init__(
            message=StreamingMessage.FILE_NOT_FOUND,
            status_code=404,
        )


class SubscriptionRequiredException(AppException):

    def __init__(self):
        super().__init__(
            message=StreamingMessage.SUBSCRIPTION_REQUIRED,
            status_code=403,
        )
        
class SubscriptionUpgradeRequiredException(AppException):

    def __init__(self):
        super().__init__(
            message=StreamingMessage.UPGRADE_REQUIRED,
            status_code=403,
        )