from datetime import timedelta
from sqlalchemy.orm import Session

from app.constants.enums import SubscriptionStatus
from app.constants.messages import SubscriptionMessage
from app.exceptions.subscription import (
    SubscriptionNotFoundException,
    SubscriptionPlanNotFoundException,
    AlreadySubscribedException,
)
from app.models.user import User
from app.models.user_subscription import UserSubscription
from app.repositories.subscription_plan_repository import (
    subscription_plan_repository,
)
from app.repositories.user_subscription_repository import (
    user_subscription_repository,
)


class SubscriptionService:

    def get_plans(
        self,
        db: Session,
    ):
        return subscription_plan_repository.get_active_plans(db)

    def subscribe(
        self,
        db: Session,
        user: User,
        plan_id: int,
    ):

        plan = subscription_plan_repository.get_by_id(
            db,
            plan_id,
        )

        if not plan:
            raise SubscriptionPlanNotFoundException()

        active_subscription = (
            user_subscription_repository.get_active_subscription(
                db,
                user.id,
            )
        )

        if active_subscription:
            raise AlreadySubscribedException()

        subscription = UserSubscription(
            user_id=user.id,
            plan_id=plan.id,
            end_date=(
                __import__("datetime")
                .datetime.now()
                + timedelta(days=plan.duration_days)
            ),
            status=SubscriptionStatus.ACTIVE,
            auto_renew=False,
        )

        user_subscription_repository.create(
            db,
            subscription,
        )

        return {
            "message": SubscriptionMessage.SUBSCRIBED,
        }

    def get_my_subscription(
        self,
        db: Session,
        user: User,
    ):

        subscription = (
            user_subscription_repository.get_active_subscription(
                db,
                user.id,
            )
        )

        if not subscription:
            raise SubscriptionNotFoundException()

        return {
            "id": subscription.id,
            "plan_name": subscription.plan.name,
            "start_date": subscription.start_date,
            "end_date": subscription.end_date,
            "status": subscription.status.value,
            "auto_renew": subscription.auto_renew,
        }

    def renew_subscription(
        self,
        db: Session,
        user: User,
        auto_renew: bool,
    ):

        subscription = (
            user_subscription_repository.get_active_subscription(
                db,
                user.id,
            )
        )

        if not subscription:
            raise SubscriptionNotFoundException()

        subscription.auto_renew = auto_renew

        user_subscription_repository.update(
            db,
            subscription,
        )

        return {
            "message": SubscriptionMessage.RENEWED,
        }

    def cancel_subscription(
        self,
        db: Session,
        user: User,
    ):

        subscription = (
            user_subscription_repository.get_active_subscription(
                db,
                user.id,
            )
        )

        if not subscription:
            raise SubscriptionNotFoundException()

        subscription.status = SubscriptionStatus.CANCELLED

        user_subscription_repository.update(
            db,
            subscription,
        )

        return {
            "message": SubscriptionMessage.CANCELLED,
        }


subscription_service = SubscriptionService()