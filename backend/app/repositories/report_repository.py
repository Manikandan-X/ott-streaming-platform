from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.constants.enums import PaymentStatus
from app.constants.enums import SubscriptionStatus
from app.models.payment import Payment
from app.models.subscription_plan import SubscriptionPlan
from app.models.user_subscription import UserSubscription


class ReportRepository:

    # ---------------------------------------
    # Monthly Revenue
    # ---------------------------------------

    def get_monthly_revenue(
        self,
        db: Session,
    ):

        current_year = datetime.now().year

        return (
            db.query(
                func.extract(
                    "month",
                    Payment.paid_at,
                ).label("month"),
                func.coalesce(
                    func.sum(
                        Payment.final_amount,
                    ),
                    0,
                ).label("revenue"),
            )
            .filter(
                Payment.status == PaymentStatus.SUCCESS,
                func.extract(
                    "year",
                    Payment.paid_at,
                )
                == current_year,
            )
            .group_by(
                func.extract(
                    "month",
                    Payment.paid_at,
                ),
            )
            .order_by(
                func.extract(
                    "month",
                    Payment.paid_at,
                ),
            )
            .all()
        )

    # ---------------------------------------
    # Subscription Summary
    # ---------------------------------------

    def get_subscription_summary(
        self,
        db: Session,
    ):

        return {
            "active": db.query(UserSubscription)
            .filter(
                UserSubscription.status
                == SubscriptionStatus.ACTIVE,
            )
            .count(),

            "paused": db.query(UserSubscription)
            .filter(
                UserSubscription.status
                == SubscriptionStatus.PAUSED,
            )
            .count(),

            "cancelled": db.query(UserSubscription)
            .filter(
                UserSubscription.status
                == SubscriptionStatus.CANCELLED,
            )
            .count(),

            "expired": db.query(UserSubscription)
            .filter(
                UserSubscription.status
                == SubscriptionStatus.EXPIRED,
            )
            .count(),
        }

    # ---------------------------------------
    # Plan Distribution
    # ---------------------------------------

    def get_plan_distribution(
        self,
        db: Session,
    ):

        return (
            db.query(
                SubscriptionPlan.name.label(
                    "plan_name",
                ),
                func.count(
                    UserSubscription.id,
                ).label(
                    "total_users",
                ),
            )
            .join(
                UserSubscription,
                UserSubscription.plan_id
                == SubscriptionPlan.id,
            )
            .group_by(
                SubscriptionPlan.name,
            )
            .all()
        )


report_repository = ReportRepository()