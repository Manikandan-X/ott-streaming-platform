from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.payment import (
    PaymentHistoryResponse,
    PaymentDetailResponse,
)
from app.services.payment_service import payment_service

router = APIRouter(
    prefix="/payments",
    tags=["Payments"],
)


@router.get(
    "",
    response_model=list[PaymentHistoryResponse],
)
def get_my_payments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return payment_service.get_my_payments(
        db,
        current_user,
    )


@router.get(
    "/{payment_id}",
    response_model=PaymentDetailResponse,
)
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return payment_service.get_payment(
        db,
        current_user,
        payment_id,
    )
    
@router.post(
    "/{payment_id}/retry",
)
def retry_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return payment_service.retry_payment(
        db=db,
        user=current_user,
        payment_id=payment_id,
    )