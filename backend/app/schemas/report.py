from decimal import Decimal

from app.schemas.base_schema import BaseSchema


# ---------------------------------------
# Monthly Revenue
# ---------------------------------------

class MonthlyRevenueResponse(BaseSchema):

    month: int
    revenue: Decimal


# ---------------------------------------
# Subscription Summary
# ---------------------------------------

class SubscriptionSummaryResponse(BaseSchema):

    active: int
    paused: int
    cancelled: int
    expired: int


# ---------------------------------------
# Plan Distribution
# ---------------------------------------

class PlanDistributionResponse(BaseSchema):

    plan_name: str
    total_users: int