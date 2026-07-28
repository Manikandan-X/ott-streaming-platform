from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.watch_history import (
    WatchHistoryMessageResponse,
    WatchHistoryRecordRequest,
    WatchHistoryResponse,
)
from app.services.watch_history_service import (
    watch_history_service,
)

router = APIRouter(
    prefix="/history",
    tags=["Watch History"],
)


@router.get(
    "/",
    response_model=list[WatchHistoryResponse],
)
def get_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return watch_history_service.get_history(
        db,
        current_user,
    )


@router.post(
    "/record",
    response_model=WatchHistoryMessageResponse,
)
def record_history(
    request: WatchHistoryRecordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return watch_history_service.record_history(
        db,
        current_user,
        request,
    )


@router.delete(
    "/clear",
    response_model=WatchHistoryMessageResponse,
)
def clear_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return watch_history_service.clear_history(
        db,
        current_user,
    )