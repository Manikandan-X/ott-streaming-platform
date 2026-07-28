from pathlib import Path

from pydantic import field_validator

from app.schemas.base_schema import BaseSchema


class FavoriteResponse(BaseSchema):
    id: int
    content_id: int
    title: str
    content_type: str
    thumbnail_url: str | None = None

    @field_validator("thumbnail_url")
    @classmethod
    def build_thumbnail_url(cls, value: str | None) -> str | None:
        if not value:
            return value
        return f"/thumbnails/{Path(value).name}"


class FavoriteMessageResponse(BaseSchema):
    message: str