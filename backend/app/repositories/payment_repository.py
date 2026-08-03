from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.repositories.base_repository import BaseRepository
from app.constants.enums import PaymentStatus


class PaymentRepository(BaseRepository):

    def __init__(self):

        super().__init__(Payment)

    def get_by_transaction_id(
        self,
        db: Session,
        transaction_id: str,
    ):
        return (
            db.query(Payment)
            .filter(
                Payment.transaction_id == transaction_id,
            )
            .first()
        )

    def get_user_payments(
        self,
        db: Session,
        user_id: int,
    ):
        return (
            db.query(Payment)
            .filter(
                Payment.user_id == user_id,
            )
            .order_by(
                Payment.paid_at.desc(),
            )
            .all()
        )

    def get_successful_payments(
        self,
        db: Session,
    ):
        return (
            db.query(Payment)
            .filter(
                Payment.status == PaymentStatus.SUCCESS,
            )
            .all()
        )
        
    def get_all_payments(
        self,
        db: Session,
    ):
        return (
            db.query(Payment)
            .order_by(
                Payment.paid_at.desc(),
            )
            .all()
        )


    def get_total_revenue(
        self,
        db: Session,
    ):
        from sqlalchemy import func

        return (
            db.query(
                func.coalesce(
                    func.sum(
                        Payment.final_amount,
                    ),
                    0,
                )
            )
            .filter(
                Payment.status == PaymentStatus.SUCCESS,
            )
            .scalar()
        )


payment_repository = PaymentRepository()