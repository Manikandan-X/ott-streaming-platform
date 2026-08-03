import uuid
from decimal import Decimal

from sqlalchemy.orm import Session

from app.constants.enums import PaymentStatus
from app.constants.messages import PaymentMessage
from app.models.payment import Payment
from app.models.user import User
from app.models.user_subscription import UserSubscription
from app.repositories.payment_repository import payment_repository


class PaymentService:

    def create_payment(
        self,
        db: Session,
        user: User,
        subscription: UserSubscription,
        amount: Decimal,
        discount_amount: Decimal,
        final_amount: Decimal,
        payment_method,
        simulate_failure: bool = False,
    ):

        payment = Payment(
            user_id=user.id,
            subscription_id=subscription.id,
            amount=amount,
            discount_amount=discount_amount,
            final_amount=final_amount,
            payment_method=payment_method,
            status=(
                PaymentStatus.FAILED
                if simulate_failure
                else PaymentStatus.SUCCESS
            ),
            transaction_id=str(uuid.uuid4()),
        )

        return payment_repository.create(
            db,
            payment,
        )

    def get_my_payments(
        self,
        db: Session,
        user: User,
    ):

        payments = payment_repository.get_user_payments(
            db,
            user.id,
        )

        result = []

        for payment in payments:

            result.append(
                {
                    "id": payment.id,
                    "transaction_id": payment.transaction_id,
                    "plan_name": payment.subscription.plan.name,
                    "amount": payment.amount,
                    "discount_amount": payment.discount_amount,
                    "final_amount": payment.final_amount,
                    "payment_method": payment.payment_method,
                    "status": payment.status,
                    "paid_at": payment.paid_at,
                }
            )

        return result

    def get_payment(
        self,
        db: Session,
        user: User,
        payment_id: int,
    ):

        payment = payment_repository.get_by_id(
            db,
            payment_id,
        )

        if not payment:

            return None

        if payment.user_id != user.id:

            return None

        return payment
    
    def retry_payment(
        self,
        db: Session,
        user: User,
        payment_id: int,
    ):

        payment = payment_repository.get_by_id(
            db,
            payment_id,
        )

        if not payment:

            return None

        if payment.user_id != user.id:

            return None

        if payment.status != PaymentStatus.FAILED:

            return {
                "message": "Only failed payments can be retried.",
            }

        payment.status = PaymentStatus.SUCCESS

        payment.transaction_id = str(
            uuid.uuid4(),
        )

        # Reactivate the subscription this payment is for -- subscribe()
        # created it as CANCELLED when the original payment failed, since
        # it has to exist before the Payment row can reference it.
        subscription = payment.subscription

        if subscription is not None:

            from datetime import datetime, timedelta
            from app.constants.enums import SubscriptionStatus

            subscription.status = SubscriptionStatus.ACTIVE
            subscription.end_date = datetime.now() + timedelta(
                days=subscription.plan.duration_days,
            )

            db.add(subscription)

        payment_repository.update(
            db,
            payment,
        )

        return {
            "message": PaymentMessage.RETRY_SUCCESS,
            "transaction_id": payment.transaction_id,
        }
    
    def get_all_payments(
        self,
        db: Session,
    ):

        payments = payment_repository.get_all_payments(
            db,
        )

        result = []

        for payment in payments:

            result.append(
                {
                    "id": payment.id,
                    "transaction_id": payment.transaction_id,
                    "user_name": payment.user.full_name,
                    "plan_name": payment.subscription.plan.name,
                    "amount": payment.amount,
                    "discount_amount": payment.discount_amount,
                    "final_amount": payment.final_amount,
                    "payment_method": payment.payment_method,
                    "status": payment.status,
                    "paid_at": payment.paid_at,
                }
            )

        return result


    def get_total_revenue(
        self,
        db: Session,
    ):
        return payment_repository.get_total_revenue(
            db,
        )


payment_service = PaymentService()