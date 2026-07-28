from datetime import datetime
from decimal import Decimal

from pydantic import Field

from app.schemas.base_schema import BaseSchema


class SubscriptionPlanResponse(BaseSchema):
    id: int
    name: str
    plan_level: int
    description: str
    price: Decimal
    duration_days: int
    max_devices: int
    video_quality: str
    download_allowed: bool


class UserSubscriptionResponse(BaseSchema):
    id: int
    plan_name: str
    start_date: datetime
    end_date: datetime
    status: str
    auto_renew: bool


class SubscriptionRenewRequest(BaseSchema):
    auto_renew: bool = Field(default=True)
    
class SubscriptionPlanCreateRequest(BaseSchema):
    name: str
    plan_level: int = Field(
        ...,
        ge=1,
        description="Ordering used to gate content -- higher number unlocks more. E.g. Free=1, Basic=2, Premium=3.",
    )
    description: str
    price: Decimal
    duration_days: int
    max_devices: int
    video_quality: str
    download_allowed: bool = False
    is_active: bool = True
    
class SubscriptionPlanUpdateRequest(BaseSchema):
    name: str
    plan_level: int = Field(..., ge=1)
    description: str
    price: Decimal
    duration_days: int
    max_devices: int
    video_quality: str
    download_allowed: bool
    is_active: bool