from starlette.status import (
    HTTP_400_BAD_REQUEST,
    HTTP_404_NOT_FOUND,
)

from app.constants.messages import SubscriptionMessage
from app.exceptions.base import AppException


class SubscriptionPlanNotFoundException(AppException):

    def __init__(self):
        super().__init__(
            message=SubscriptionMessage.PLAN_NOT_FOUND,
            status_code=HTTP_404_NOT_FOUND,
        )


class SubscriptionNotFoundException(AppException):

    def __init__(self):
        super().__init__(
            message=SubscriptionMessage.NO_ACTIVE_SUBSCRIPTION,
            status_code=HTTP_404_NOT_FOUND,
        )


class AlreadySubscribedException(AppException):

    def __init__(self):
        super().__init__(
            message=SubscriptionMessage.ALREADY_SUBSCRIBED,
            status_code=HTTP_400_BAD_REQUEST,
        )