from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.favorite import (
    FavoriteMessageResponse,
    FavoriteResponse,
)
from app.services.favorite_service import favorite_service

router = APIRouter(
    prefix="/favorites",
    tags=["Favorites"],
)


@router.get(
    "/",
    response_model=list[FavoriteResponse],
)
def get_favorites(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return favorite_service.get_favorites(
        db,
        current_user,
    )


@router.post(
    "/{content_id}",
    response_model=FavoriteMessageResponse,
)
def add_favorite(
    content_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return favorite_service.add_favorite(
        db,
        current_user,
        content_id,
    )


@router.delete(
    "/{content_id}",
    response_model=FavoriteMessageResponse,
)
def remove_favorite(
    content_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return favorite_service.remove_favorite(
        db,
        current_user,
        content_id,
    )