from fastapi import APIRouter, Depends
from fastapi import File
from fastapi import Form
from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.api.dependencies.admin import get_current_admin
from app.core.database import get_db
from app.models.user import User
from app.schemas.admin import (
    AdminApplyDiscountRequest,
    AdminUpdateContentRequest,
    AdminUpdateUserRequest,
    DashboardResponse,AdminContentResponse,
    AdminChangeSubscriptionRequest,
    AdminAuditLogResponse,
    AdminCreditRequest,
)

from app.schemas.subscription import (
    SubscriptionPlanCreateRequest,
    SubscriptionPlanUpdateRequest,
    SubscriptionPlanResponse,
)

from app.schemas.admin import CategoryResponse
from app.schemas.subscription import (
    SubscriptionPlanResponse,
)
from app.schemas.user import UserResponse
from app.services.admin_service import admin_service
from app.schemas.payment import AdminPaymentResponse
from app.services.payment_service import payment_service

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(get_current_admin)],
)


# ============================
# User Management
# ============================

@router.get(
    "/users",
    response_model=list[UserResponse],
)
def get_users(
    db: Session = Depends(get_db),
):
    return admin_service.get_users(db)


@router.get(
    "/users/{user_id}",
    response_model=UserResponse,
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
):
    return admin_service.get_user(
        db,
        user_id,
    )


@router.put(
    "/users/{user_id}",
    response_model=UserResponse,
)
def update_user(
    user_id: int,
    request: AdminUpdateUserRequest,
    db: Session = Depends(get_db),
):
    return admin_service.update_user(
        db,
        user_id,
        request,
    )


@router.delete(
    "/users/{user_id}",
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
):
    return admin_service.delete_user(
        db,
        user_id,
    )
    
@router.patch(
    "/users/{user_id}/subscription",
)
def change_user_subscription(
    user_id: int,
    request: AdminChangeSubscriptionRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return admin_service.change_user_subscription(
        db=db,
        admin=current_admin,
        user_id=user_id,
        plan_id=request.plan_id,
    )

@router.patch(
    "/users/{user_id}/pause-subscription",
)
def pause_subscription(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return admin_service.pause_subscription(
        db=db,
        admin=current_admin,
        user_id=user_id,
    )
    

@router.patch(
    "/users/{user_id}/resume-subscription",
)
def resume_subscription(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return admin_service.resume_subscription(
        db=db,
        admin=current_admin,
        user_id=user_id,
    )

@router.post(
    "/users/{user_id}/credits",
)
def add_credit(
    user_id: int,
    request: AdminCreditRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return admin_service.add_credit(
        db=db,
        admin=current_admin,
        user_id=user_id,
        request=request,
    )

@router.patch(
    "/users/{user_id}/discount",
)
def apply_discount(
    user_id: int,
    request: AdminApplyDiscountRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return admin_service.apply_discount(
        db=db,
        admin=current_admin,
        user_id=user_id,
        request=request,
    )
        
# ============================
# Content Management
# ============================

@router.post(
    "/content",
    response_model=AdminContentResponse,
)
def create_content(
    title: str = Form(...),
    description: str | None = Form(None),
    content_type: str = Form(...),
    category_id: int = Form(...),
    subscription_plan_id: int = Form(...),
    duration: int = Form(...),
    release_year: int = Form(...),
    is_featured: bool = Form(False),
    is_trending: bool = Form(False),
    media: UploadFile = File(...),
    thumbnail: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    return admin_service.create_content(
        db=db,
        title=title,
        description=description,
        content_type=content_type,
        category_id=category_id,
        subscription_plan_id=subscription_plan_id,
        duration=duration,
        release_year=release_year,
        is_featured=is_featured,
        is_trending=is_trending,
        media=media,
        thumbnail=thumbnail,
    )


@router.get(
    "/content",
    response_model=list[AdminContentResponse],
)
def get_contents(
    db: Session = Depends(get_db),
):
    return admin_service.get_contents(db)


@router.get(
    "/content/{content_id}",
    response_model=AdminContentResponse,
)
def get_content(
    content_id: int,
    db: Session = Depends(get_db),
):
    return admin_service.get_content(
        db,
        content_id,
    )


@router.put(
    "/content/{content_id}",
    response_model=AdminContentResponse,
)
def update_content(
    content_id: int,
    request: AdminUpdateContentRequest,
    db: Session = Depends(get_db),
):
    return admin_service.update_content(
        db,
        content_id,
        request,
    )


@router.delete(
    "/content/{content_id}",
)
def delete_content(
    content_id: int,
    db: Session = Depends(get_db),
):
    return admin_service.delete_content(
        db,
        content_id,
    )


@router.patch(
    "/content/{content_id}/enable",
)
def enable_content(
    content_id: int,
    db: Session = Depends(get_db),
):
    return admin_service.enable_content(
        db,
        content_id,
    )


@router.patch(
    "/content/{content_id}/disable",
)
def disable_content(
    content_id: int,
    db: Session = Depends(get_db),
):
    return admin_service.disable_content(
        db,
        content_id,
    )


# ============================
# Subscription Plans
# ============================

@router.post(
    "/plans",
    response_model=SubscriptionPlanResponse,
)
def create_plan(
    request: SubscriptionPlanCreateRequest,
    db: Session = Depends(get_db),
):
    return admin_service.create_plan(
        db,
        request,
    )


@router.get(
    "/plans",
    response_model=list[SubscriptionPlanResponse],
)
def get_plans(
    db: Session = Depends(get_db),
):
    return admin_service.get_plans(db)


@router.put(
    "/plans/{plan_id}",
    response_model=SubscriptionPlanResponse,
)
def update_plan(
    plan_id: int,
    request: SubscriptionPlanUpdateRequest,
    db: Session = Depends(get_db),
):
    return admin_service.update_plan(
        db,
        plan_id,
        request,
    )


@router.delete(
    "/plans/{plan_id}",
)
def delete_plan(
    plan_id: int,
    db: Session = Depends(get_db),
):
    return admin_service.delete_plan(
        db,
        plan_id,
    )


@router.get(
    "/categories",
    response_model=list[CategoryResponse],
)
def get_categories(
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin),
):
    return admin_service.get_categories(
        db,
    )

@router.get(
    "/audit-logs",
    response_model=list[AdminAuditLogResponse],
)
def get_audit_logs(
    db: Session = Depends(get_db),
):
    return admin_service.get_audit_logs(
        db,
    )
    
# ============================
# Payments
# ============================

@router.get(
    "/payments",
    response_model=list[AdminPaymentResponse],
)
def get_all_payments(
    db: Session = Depends(get_db),
):
    return payment_service.get_all_payments(
        db,
    )


@router.get(
    "/payments/revenue",
)
def total_revenue(
    db: Session = Depends(get_db),
):
    return {
        "total_revenue": payment_service.get_total_revenue(
            db,
        )
    }
    
# ============================
# Dashboard
# ============================
        
@router.get(
    "/dashboard",
    response_model=DashboardResponse,
)
def dashboard(
    db: Session = Depends(get_db),
):
    return admin_service.dashboard(db)