from pathlib import Path

from pydantic import field_validator

from app.constants.enums import ContentType
from app.schemas.base_schema import BaseSchema


class CategoryResponse(BaseSchema):
    id: int
    name: str
    description: str | None


class ContentResponse(BaseSchema):
    id: int
    title: str
    description: str | None
    content_type: ContentType

    category_id: int
    category_name: str

    subscription_plan_id: int
    subscription_plan_name: str

    thumbnail_url: str | None

    duration: int
    release_year: int

    is_featured: bool
    is_trending: bool

    @field_validator("thumbnail_url")
    @classmethod
    def build_thumbnail_url(cls, value: str | None) -> str | None:
        """
        Stored as a raw filesystem path (e.g. "app/uploads/thumbnails/xxx.jpg").
        Convert to the public path served by the /thumbnails static mount
        in main.py, so the frontend can load it directly with no auth --
        artwork is intentionally browsable before subscribing.
        """
        if not value:
            return value
        return f"/thumbnails/{Path(value).name}"