from fastapi import APIRouter, Depends
from fastapi import File
from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.profile import (
    ProfileMessageResponse,
    ProfileResponse,
    ProfileUpdateRequest,
)
from app.services.profile_service import profile_service

router = APIRouter(
    prefix="/profile",
    tags=["Profile"],
)


@router.get(
    "/",
    response_model=ProfileResponse,
)
def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return profile_service.get_profile(
        db,
        current_user,
    )


@router.put(
    "/",
    response_model=ProfileResponse,
)
def update_profile(
    request: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return profile_service.update_profile(
        db,
        current_user,
        request,
    )


@router.put(
    "/avatar",
    response_model=ProfileMessageResponse,
)
def update_avatar(
    avatar: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return profile_service.update_avatar(
        db=db,
        current_user=current_user,
        avatar=avatar,
    )