from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies.api_key import get_valid_api_key
from app.api.dependencies.auth import get_current_active_user
from app.core.database import get_db
from app.models.api_key import ApiKey
from app.models.user import User
from app.services.streaming_service import streaming_service

router = APIRouter(
    prefix="/stream",
    tags=["Streaming"],
)


@router.get("/video/{content_id}")
def stream_video(
    content_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    api_key: ApiKey = Depends(get_valid_api_key),
):
    return streaming_service.stream_video(
        db,
        current_user,
        content_id,
    )


@router.get("/music/{content_id}")
def stream_music(
    content_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    api_key: ApiKey = Depends(get_valid_api_key),
):
    return streaming_service.stream_music(
        db,
        current_user,
        content_id,
    )


@router.get("/thumbnail/{content_id}")
def stream_thumbnail(
    content_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    api_key: ApiKey = Depends(get_valid_api_key),
):
    return streaming_service.stream_thumbnail(
        db,
        current_user,
        content_id,
    )