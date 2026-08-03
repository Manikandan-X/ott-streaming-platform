from datetime import datetime
from pathlib import Path

from pydantic import EmailStr, Field, field_validator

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

    @field_validator("avatar_url")
    @classmethod
    def build_avatar_url(cls, value: str | None) -> str | None:
        """
        avatar_url is stored as a raw filesystem path, e.g.
        "app/uploads/avatars/xxx.webp" -- but your /avatars static mount
        in main.py only serves "/avatars/xxx.webp". Strip to just the
        filename and rebuild the public path the frontend can load.
        """
        if not value:
            return value
        return f"/avatars/{Path(value).name}"


class ProfileUpdateRequest(BaseSchema):
    full_name: str = Field(
        ...,
        min_length=3,
        max_length=100,
    )


class ProfileMessageResponse(BaseSchema):
    message: str