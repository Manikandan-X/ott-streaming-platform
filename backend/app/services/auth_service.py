from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    verify_password,
)
from app.exceptions.auth import InvalidCredentialsException
from app.repositories.user_repository import user_repository


class AuthService:

    def login(
        self,
        db: Session,
        email: str,
        password: str,
    ):

        user = user_repository.get_by_email(
            db,
            email,
        )

        if not user:
            raise InvalidCredentialsException()

        if not verify_password(
            password,
            user.password_hash,
        ):
            raise InvalidCredentialsException()

        access_token = create_access_token(
            subject=user.id,
        )

        refresh_token = create_refresh_token(
            subject=user.id,
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    def refresh_access_token(
        self,
        refresh_token: str,
    ):

        payload = decode_refresh_token(
            refresh_token,
        )

        access_token = create_access_token(
            subject=payload["sub"],
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    def logout(
        self,
    ):
        return {
            "message": "Logged out successfully.",
        }


auth_service = AuthService()