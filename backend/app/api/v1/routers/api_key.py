from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.api_key import (
    ApiKeyGenerateResponse,
    ApiKeyResponse,
)
from app.schemas.common import MessageResponse
from app.services.api_key_service import api_key_service

router = APIRouter(
    prefix="/api-keys",
    tags=["API Keys"],
)


@router.post(
    "/generate",
    response_model=ApiKeyGenerateResponse,
    status_code=status.HTTP_201_CREATED,
)
def generate_api_key(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return api_key_service.generate(
        db=db,
        user=current_user,
    )


@router.get(
    "/my-key",
    response_model=ApiKeyResponse,
)
def get_my_key(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return api_key_service.get_my_key(
        db=db,
        user=current_user,
    )


@router.put(
    "/regenerate",
    response_model=ApiKeyGenerateResponse,
)
def regenerate_api_key(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return api_key_service.regenerate(
        db=db,
        user=current_user,
    )


@router.delete(
    "/revoke",
    response_model=MessageResponse,
)
def revoke_api_key(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return api_key_service.revoke(
        db=db,
        user=current_user,
    )