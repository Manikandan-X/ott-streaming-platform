from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.subscription import (
    SubscriptionPlanResponse,
    UserSubscriptionResponse,
    SubscriptionRenewRequest,
    ProrationPreviewResponse,
    ChangePlanResponse,
    UsageMetricsResponse,
)
from app.services.subscription_service import subscription_service
from app.schemas.payment import PaymentCreateRequest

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
    request: PaymentCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return subscription_service.subscribe(
        db=db,
        user=current_user,
        plan_id=plan_id,
        payment_method=request.payment_method,
        simulate_failure=request.simulate_failure,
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

@router.get(
    "/usage-metrics",
    response_model=UsageMetricsResponse,
)
def get_usage_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return subscription_service.get_usage_metrics(
        db=db,
        user=current_user,
    )
    
@router.get(
    "/proration-preview/{new_plan_id}",
    response_model=ProrationPreviewResponse,
)
def preview_proration(
    new_plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return subscription_service.preview_proration(
        db=db,
        user=current_user,
        new_plan_id=new_plan_id,
    )

@router.put(
    "/change-plan/{new_plan_id}",
    response_model=ChangePlanResponse,
)
def change_plan(
    new_plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return subscription_service.change_plan(
        db=db,
        user=current_user,
        new_plan_id=new_plan_id,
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