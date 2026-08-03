from fastapi import APIRouter
from fastapi import Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.dependencies.admin import get_current_admin
from app.core.database import get_db

from app.schemas.report import (
    MonthlyRevenueResponse,
    SubscriptionSummaryResponse,
    PlanDistributionResponse,
)

from app.services.report_service import (
    report_service,
)


router = APIRouter(
    prefix="/admin/reports",
    tags=["Reports"],
    dependencies=[
        Depends(get_current_admin),
    ],
)


# ---------------------------------------
# Monthly Revenue
# ---------------------------------------

@router.get(
    "/monthly-revenue",
    response_model=list[MonthlyRevenueResponse],
)
def monthly_revenue(
    db: Session = Depends(get_db),
):

    return report_service.get_monthly_revenue(
        db,
    )


# ---------------------------------------
# Subscription Summary
# ---------------------------------------

@router.get(
    "/subscription-summary",
    response_model=SubscriptionSummaryResponse,
)
def subscription_summary(
    db: Session = Depends(get_db),
):

    return report_service.get_subscription_summary(
        db,
    )


# ---------------------------------------
# Plan Distribution
# ---------------------------------------

@router.get(
    "/plan-distribution",
    response_model=list[PlanDistributionResponse],
)
def plan_distribution(
    db: Session = Depends(get_db),
):

    return report_service.get_plan_distribution(
        db,
    )
    
@router.get(
    "/export/csv",
)
def export_csv(
    db: Session = Depends(get_db),
):

    csv_file = report_service.export_csv(
        db,
    )

    return StreamingResponse(
        csv_file,
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=monthly_report.csv",
        },
    )
    
@router.get(
    "/export/pdf",
)
def export_pdf(
    db: Session = Depends(get_db),
):

    pdf = report_service.export_pdf(
        db,
    )

    return StreamingResponse(
        pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
            "attachment; filename=monthly_report.pdf",
        },
    )
    
@router.post(
    "/send-email",
)
def send_reports(
    db: Session = Depends(get_db),
):

    return report_service.send_reports_to_admins(
        db,
    )