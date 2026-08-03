from app.constants.enums import ContentType
from app.schemas.base_schema import BaseSchema
from pathlib import Path
from pydantic import ConfigDict, field_validator
from datetime import datetime
from decimal import Decimal

class AdminUpdateUserRequest(BaseSchema):
    full_name: str
    is_active: bool
    is_verified: bool


class AdminCreateContentRequest(BaseSchema):
    title: str
    description: str | None = None
    content_type: ContentType
    category_id: int
    subscription_plan_id: int
    duration: int
    release_year: int
    is_featured: bool = False
    is_trending: bool = False


class AdminUpdateContentRequest(BaseSchema):
    title: str
    description: str | None = None
    content_type: ContentType
    category_id: int
    subscription_plan_id: int
    duration: int
    release_year: int
    is_featured: bool
    is_trending: bool
    is_active: bool

class AdminContentResponse(BaseSchema):
    id: int
    title: str
    description: str | None
    content_type: ContentType
    category_id: int
    subscription_plan_id: int
    duration: int
    release_year: int
    is_featured: bool
    is_trending: bool
    is_active: bool
    thumbnail_url: str | None = None

    @field_validator("thumbnail_url")
    @classmethod
    def build_thumbnail_url(cls, value: str | None) -> str | None:
        if not value:
            return value
        return f"/thumbnails/{Path(value).name}"
    
class DashboardResponse(BaseSchema):
    total_users: int
    total_subscribers: int
    total_revenue: float
    total_movies: int
    total_music: int
    streams_today: int
    
class CategoryResponse(BaseSchema):
    id: int
    name: str

    model_config = ConfigDict(
        from_attributes=True,
    )
    
class AdminChangeSubscriptionRequest(BaseSchema):

    plan_id: int
    
class AdminAuditLogResponse(BaseSchema):
    id: int
    admin_user_id: int
    affected_user_id: int
    action: str
    description: str
    created_at: datetime
    
class AdminCreditRequest(BaseSchema):

    amount: Decimal
    
class AdminApplyDiscountRequest(BaseSchema):

    discount_percentage: int = 0
    discount_amount: Decimal = Decimal("0")