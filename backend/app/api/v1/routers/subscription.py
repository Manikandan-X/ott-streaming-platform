from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.subscription import (
    SubscriptionPlanResponse,
    UserSubscriptionResponse,
    SubscriptionRenewRequest,
)
from app.services.subscription_service import subscription_service

router = APIRouter(
    prefix="/subscriptions",
    tags=["Subscriptions"],
)

@router.get(
    "/plans",
    response_model=list[SubscriptionPlanResponse],
)
def get_plans(
    db: Session = Depends(get_db),
):
    return subscription_service.get_plans(db)

@router.post(
    "/subscribe/{plan_id}",
    status_code=status.HTTP_201_CREATED,
)
def subscribe(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return subscription_service.subscribe(
        db=db,
        user=current_user,
        plan_id=plan_id,
    )
    
@router.get(
    "/my-subscription",
    response_model=UserSubscriptionResponse,
)
def my_subscription(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return subscription_service.get_my_subscription(
        db=db,
        user=current_user,
    )
    
@router.put(
    "/renew",
)
def renew_subscription(
    request: SubscriptionRenewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return subscription_service.renew_subscription(
        db=db,
        user=current_user,
        auto_renew=request.auto_renew,
    )
    
@router.delete(
    "/cancel",
)
def cancel_subscription(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return subscription_service.cancel_subscription(
        db=db,
        user=current_user,
    )