from sqlalchemy.orm import Session

from app.models.subscription_plan import SubscriptionPlan
from app.repositories.base_repository import BaseRepository


class SubscriptionPlanRepository(BaseRepository):

    def __init__(self):
        super().__init__(SubscriptionPlan)

    def get_active_plans(
        self,
        db: Session,
    ):
        return (
            db.query(SubscriptionPlan)
            .filter(SubscriptionPlan.is_active.is_(True))
            .all()
        )


subscription_plan_repository = SubscriptionPlanRepository()