from sqlalchemy import func
from sqlalchemy.orm import Session

from app.constants.enums import ContentType, SubscriptionStatus
from app.models.content import Content
from app.models.user import User
from app.models.user_subscription import UserSubscription
from app.models.subscription_plan import SubscriptionPlan

class AdminRepository:

    def get_dashboard_statistics(
        self,
        db: Session,
    ):

        total_users = (
            db.query(func.count(User.id))
            .scalar()
            or 0
        )

        total_subscribers = (
            db.query(func.count(UserSubscription.id))
            .filter(
                UserSubscription.status == SubscriptionStatus.ACTIVE,
            )
            .scalar()
            or 0
        )
        
        total_revenue = (
            db.query(func.sum(SubscriptionPlan.price))
            .join(
                UserSubscription,
                UserSubscription.plan_id == SubscriptionPlan.id,
            )
            .filter(
                UserSubscription.status == SubscriptionStatus.ACTIVE,
            )
            .scalar()
            or 0
        )

        total_movies = (
            db.query(func.count(Content.id))
            .filter(
                Content.content_type == ContentType.MOVIE,
                Content.is_active.is_(True),
            )
            .scalar()
            or 0
        )

        total_music = (
            db.query(func.count(Content.id))
            .filter(
                Content.content_type == ContentType.MUSIC,
                Content.is_active.is_(True),
            )
            .scalar()
            or 0
        )

        # No payment module yet
        total_revenue = 0.0

        # Streaming module not implemented yet
        streams_today = 0

        return {
            "total_users": total_users,
            "total_subscribers": total_subscribers,
            "total_revenue": total_revenue,
            "total_movies": total_movies,
            "total_music": total_music,
            "streams_today": streams_today,
        }


admin_repository = AdminRepository()