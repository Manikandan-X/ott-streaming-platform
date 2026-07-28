from datetime import datetime
from pathlib import Path

from pydantic import field_validator

from app.schemas.base_schema import BaseSchema


class WatchHistoryRecordRequest(BaseSchema):
    content_id: int
    watched_duration: int
    completed: bool = False


class WatchHistoryResponse(BaseSchema):
    id: int
    content_id: int
    title: str
    content_type: str
    thumbnail_url: str | None = None
    watched_duration: int
    completed: bool
    last_watched_at: datetime

    @field_validator("thumbnail_url")
    @classmethod
    def build_thumbnail_url(cls, value: str | None) -> str | None:
        if not value:
            return value
        return f"/thumbnails/{Path(value).name}"


class WatchHistoryMessageResponse(BaseSchema):
    message: str