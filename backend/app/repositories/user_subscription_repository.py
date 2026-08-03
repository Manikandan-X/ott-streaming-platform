from sqlalchemy.orm import Session

from app.models.user_subscription import UserSubscription
from app.repositories.base_repository import BaseRepository
from app.constants.enums import SubscriptionStatus


class UserSubscriptionRepository(BaseRepository):

    def __init__(self):
        super().__init__(UserSubscription)

    def get_active_subscription(
        self,
        db: Session,
        user_id: int,
    ):
        return (
            db.query(UserSubscription)
            .filter(
                UserSubscription.user_id == user_id,
                UserSubscription.status == SubscriptionStatus.ACTIVE,
            )
            .first()
        )

    def get_by_user_id(
        self,
        db: Session,
        user_id: int,
    ):
        # BUG FIX: this had no status filter (correct) but also no
        # ordering, so `.first()` could return an arbitrary old
        # subscription row for users with subscription history (e.g.
        # cancelled once, resubscribed later) instead of their current
        # one. Ordering by id desc gets the most recent row -- this is
        # also what streaming_service._validate_subscription now uses
        # to correctly see PAUSED/EXPIRED/CANCELLED subscriptions instead
        # of only ever seeing ACTIVE ones.
        return (
            db.query(UserSubscription)
            .filter(UserSubscription.user_id == user_id)
            .order_by(UserSubscription.id.desc())
            .first()
        )


user_subscription_repository = UserSubscriptionRepository()
