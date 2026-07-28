from datetime import datetime

from pydantic import EmailStr, Field

from app.constants.enums import UserRole
from app.schemas.base_schema import BaseSchema


class ProfileResponse(BaseSchema):
    id: int
    full_name: str
    email: EmailStr
    avatar_url: str | None = None
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime


class ProfileUpdateRequest(BaseSchema):
    full_name: str = Field(
        ...,
        min_length=3,
        max_length=100,
    )


class ProfileMessageResponse(BaseSchema):
    message: str