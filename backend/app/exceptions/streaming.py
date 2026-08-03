from app.constants.messages import StreamingMessage
from app.exceptions.base import AppException
from fastapi import status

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
        
class SubscriptionPausedException(AppException):

    def __init__(self):
        super().__init__(
            message="Subscription is currently paused.",
            status_code=403,
        )
        
class SubscriptionExpiredException(AppException):

    def __init__(self):

        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            message=StreamingMessage.SUBSCRIPTION_EXPIRED,
        )