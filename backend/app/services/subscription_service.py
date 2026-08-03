from datetime import timedelta
from decimal import Decimal
from datetime import datetime

from sqlalchemy.orm import Session

from app.constants.enums import SubscriptionStatus
from app.constants.messages import SubscriptionMessage
from app.exceptions.subscription import (
    SubscriptionNotFoundException,
    SubscriptionPlanNotFoundException,
    AlreadySubscribedException,
)
from app.services.payment_service import payment_service
from app.schemas.payment import PaymentCreateRequest
from app.models.user import User
from app.models.user_subscription import UserSubscription
from app.repositories.subscription_plan_repository import (
    subscription_plan_repository,
)
from app.repositories.watch_history_repository import (
    watch_history_repository,
)
from app.repositories.user_subscription_repository import (
    user_subscription_repository,
)
from app.constants.enums import PaymentMethod

from app.services.payment_service import (
        payment_service,
    )


class SubscriptionService:

    def get_plans(
        self,
        db: Session,
    ):
        return subscription_plan_repository.get_active_plans(
            db,
        )

    def _calculate_proration(
        self,
        subscription: UserSubscription,
        new_plan,
    ):

        current_plan = subscription.plan

        now = datetime.utcnow()

        remaining_days = (
            subscription.end_date.replace(
                tzinfo=None,
            )
            - now
        ).days

        if remaining_days < 0:

            remaining_days = 0

        unused_amount = (
            Decimal(current_plan.price)
            * Decimal(remaining_days)
            / Decimal(current_plan.duration_days)
        )

        if new_plan.plan_level > current_plan.plan_level:

            amount_to_pay = (
                Decimal(new_plan.price)
                - unused_amount
            )

            if amount_to_pay < 0:

                amount_to_pay = Decimal("0")

            action = "UPGRADE"

        elif new_plan.plan_level < current_plan.plan_level:

            amount_to_pay = Decimal("0")

            action = "DOWNGRADE"

        else:

            amount_to_pay = Decimal("0")

            action = "NO_CHANGE"

        return {
            "current_plan": current_plan,
            "remaining_days": remaining_days,
            "unused_amount": round(
                unused_amount,
                2,
            ),
            "amount_to_pay": round(
                amount_to_pay,
                2,
            ),
            "action": action,
        }
    
    def subscribe(
        self,
        db: Session,
        user: User,
        plan_id: int,
        payment_method,
        simulate_failure: bool = False,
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

        # ---------------------------------------
        # Calculate Discount
        # ---------------------------------------

        original_price = Decimal(plan.price)

        discount_amount = Decimal("0")

        # Percentage Discount
        if user.discount_percentage > 0:

            discount_amount += (
                original_price
                * Decimal(user.discount_percentage)
                / Decimal("100")
            )

        # Fixed Discount
        if user.discount_amount > 0:

            discount_amount += user.discount_amount

        final_price = original_price - discount_amount

        if final_price < Decimal("0"):

            final_price = Decimal("0")

        # ---------------------------------------
        # Create Subscription
        # ---------------------------------------

        subscription = UserSubscription(
            user_id=user.id,
            plan_id=plan.id,
            end_date=(
                __import__("datetime")
                .datetime.now()
                + timedelta(
                    days=plan.duration_days,
                )
            ),
            status=SubscriptionStatus.ACTIVE,
            auto_renew=False,
        )

        user_subscription_repository.create(
            db,
            subscription,
        )
        
        payment = payment_service.create_payment(
            db=db,
            user=user,
            subscription=subscription,
            amount=original_price,
            discount_amount=discount_amount,
            final_amount=final_price,
            payment_method=payment_method,
            simulate_failure=simulate_failure,
        )

        if simulate_failure:
            # Payment failed -- revoke the access we provisionally granted
            # when the subscription row was created above.
            subscription.status = SubscriptionStatus.CANCELLED
            user_subscription_repository.update(db, subscription)

        # ---------------------------------------
        # Reset One-Time Discount
        # ---------------------------------------

        user.discount_percentage = 0
        user.discount_amount = Decimal("0")

        db.commit()

        db.refresh(
            user,
        )

        return {
            "message": SubscriptionMessage.SUBSCRIBED,
            "transaction_id": payment.transaction_id,
            "payment_id": payment.id,
            "original_price": original_price,
            "discount_amount": discount_amount,
            "final_price": final_price,
            "payment_status": payment.status,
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

    def get_usage_metrics(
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

        metrics = (
            watch_history_repository.get_usage_metrics(
                db,
                user.id,
            )
        )

        watched_contents = (
            metrics.watched_contents or 0
        )

        completed_contents = (
            metrics.completed_contents or 0
        )

        total_watch_minutes = (
            metrics.watch_minutes or 0
        )

        max_devices = (
            subscription.plan.max_devices
        )

        devices_used = 1

        usage_percentage = int(
            (devices_used / max_devices) * 100
        )

        warning = (
            usage_percentage >= 80
        )

        exceeded = (
            devices_used > max_devices
        )

        return {
            "plan_name": subscription.plan.name,
            "devices_used": devices_used,
            "max_devices": max_devices,
            "watched_contents": watched_contents,
            "completed_contents": completed_contents,
            "total_watch_minutes": total_watch_minutes,
            "usage_percentage": usage_percentage,
            "warning": warning,
            "exceeded": exceeded,
        }
    
    def preview_proration(
        self,
        db: Session,
        user: User,
        new_plan_id: int,
    ):

        subscription = (
            user_subscription_repository.get_active_subscription(
                db,
                user.id,
            )
        )

        if not subscription:

            raise SubscriptionNotFoundException()

        new_plan = subscription_plan_repository.get_by_id(
            db,
            new_plan_id,
        )

        if not new_plan:

            raise SubscriptionPlanNotFoundException()

        proration = self._calculate_proration(
            subscription,
            new_plan,
        )

        return {
            "current_plan": proration["current_plan"].name,
            "new_plan": new_plan.name,
            "remaining_days": proration["remaining_days"],
            "unused_amount": proration["unused_amount"],
            "new_plan_price": Decimal(
                new_plan.price,
            ),
            "amount_to_pay": proration["amount_to_pay"],
            "action": proration["action"],
        }
        
    def change_plan(
        self,
        db: Session,
        user: User,
        new_plan_id: int,
    ):

        subscription = (
            user_subscription_repository.get_active_subscription(
                db,
                user.id,
            )
        )

        if not subscription:

            raise SubscriptionNotFoundException()

        new_plan = subscription_plan_repository.get_by_id(
            db,
            new_plan_id,
        )

        if not new_plan:

            raise SubscriptionPlanNotFoundException()

        current_plan = subscription.plan

        if current_plan.id == new_plan.id:

            return {
                "message": "You are already subscribed to this plan.",
                "old_plan": current_plan.name,
                "new_plan": new_plan.name,
                "amount_paid": Decimal("0"),
            }

        proration = self._calculate_proration(
            subscription,
            new_plan,
        )

        amount_to_pay = proration["amount_to_pay"]

        if proration["action"] == "UPGRADE":

            

            payment_service.create_payment(
                db=db,
                user=user,
                subscription=subscription,
                amount=Decimal(new_plan.price),
                discount_amount=proration["unused_amount"],
                final_amount=amount_to_pay,
                payment_method=PaymentMethod.CARD,
            )

        subscription.plan_id = new_plan.id

        # BUG FIX: this previously only updated plan_id, leaving end_date
        # from the OLD plan's cycle untouched -- e.g. switching from a
        # 30-day plan to a 2-day plan kept showing the original 30-day
        # expiry. The proration math above already charges/credits based
        # on a full new cycle on the new plan, so start one here too.
        subscription.end_date = datetime.utcnow() + timedelta(
            days=new_plan.duration_days,
        )

        user_subscription_repository.update(
            db,
            subscription,
        )

        return {
            "message": "Subscription plan updated successfully.",
            "old_plan": current_plan.name,
            "new_plan": new_plan.name,
            "amount_paid": amount_to_pay,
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