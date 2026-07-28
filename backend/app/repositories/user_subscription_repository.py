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
        return (
            db.query(UserSubscription)
            .filter(UserSubscription.user_id == user_id)
            .first()
        )


user_subscription_repository = UserSubscriptionRepository()