from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.user import (
    ChangePasswordRequest,
    RefreshTokenRequest,
    Token,
    UserCreate,
    UserResponse,
)
from app.services.user_service import user_service
from app.services.auth_service import auth_service
from app.api.dependencies.auth import get_current_user

from app.models.user import User
from app.constants.messages import AuthMessage

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    user: UserCreate,
    db: Session = Depends(get_db),
):

    return user_service.register_user(db, user)


@router.post(
    "/login",
    response_model=Token,
    summary="User Login",
    description="Authenticate user and return JWT access token.",
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    return auth_service.login(
        db=db,
        email=form_data.username,
        password=form_data.password,
    )
    
@router.get(
    "/me",
    response_model=UserResponse,
)
def get_me(
    current_user: User = Depends(get_current_user),
):

    return current_user

@router.put(
    "/change-password",
    status_code=status.HTTP_200_OK,
)
def change_password(
    request: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_service.change_password(
        db=db,
        current_user=current_user,
        current_password=request.current_password,
        new_password=request.new_password,
    )

    return {
        "message": AuthMessage.PASSWORD_CHANGED,
    }
    
@router.post(
    "/refresh-token",
    response_model=Token,
)
def refresh_token(
    request: RefreshTokenRequest,
):
    return auth_service.refresh_access_token(
        request.refresh_token,
    )
    
@router.post(
    "/logout",
)
def logout(
    current_user: User = Depends(get_current_user),
):
    return auth_service.logout()