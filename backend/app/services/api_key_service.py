from datetime import datetime, timedelta, timezone
import secrets

from sqlalchemy.orm import Session

from app.constants.messages import ApiKeyMessage
from app.exceptions.api_key import (
    ApiKeyAlreadyExistsException,
    ApiKeyNotFoundException,
)
from app.models.api_key import ApiKey
from app.models.user import User
from app.repositories.api_key_repository import api_key_repository


class ApiKeyService:

    API_KEY_EXPIRY_DAYS = 365

    def generate(
        self,
        db: Session,
        user: User,
    ):

        existing_key = api_key_repository.get_by_user_id(
            db,
            user.id,
        )

        if existing_key and existing_key.is_active:
            raise ApiKeyAlreadyExistsException()

        api_key = ApiKey(
            user_id=user.id,
            api_key=secrets.token_hex(32),
            expires_at=datetime.now(timezone.utc)
            + timedelta(days=self.API_KEY_EXPIRY_DAYS),
            is_active=True,
        )

        api_key_repository.create(
            db,
            api_key,
        )

        return {
            "message": ApiKeyMessage.GENERATED,
            "api_key": api_key.api_key,
            "expires_at": api_key.expires_at,
        }

    def get_my_key(
        self,
        db: Session,
        user: User,
    ):

        api_key = api_key_repository.get_by_user_id(
            db,
            user.id,
        )

        if not api_key or not api_key.is_active:
            raise ApiKeyNotFoundException()

        return {
            "api_key": api_key.api_key,
            "expires_at": api_key.expires_at,
        }

    def regenerate(
        self,
        db: Session,
        user: User,
    ):

        api_key = api_key_repository.get_by_user_id(
            db,
            user.id,
        )

        if not api_key:
            raise ApiKeyNotFoundException()

        api_key.api_key = secrets.token_hex(32)
        api_key.is_active = True
        api_key.expires_at = (
            datetime.now(timezone.utc)
            + timedelta(days=self.API_KEY_EXPIRY_DAYS)
        )

        api_key_repository.update(
            db,
            api_key,
        )

        return {
            "message": ApiKeyMessage.REGENERATED,
            "api_key": api_key.api_key,
            "expires_at": api_key.expires_at,
        }

    def revoke(
        self,
        db: Session,
        user: User,
    ):

        api_key = api_key_repository.get_by_user_id(
            db,
            user.id,
        )

        if not api_key:
            raise ApiKeyNotFoundException()

        api_key.is_active = False

        api_key_repository.update(
            db,
            api_key,
        )

        return {
            "message": ApiKeyMessage.REVOKED,
        }


api_key_service = ApiKeyService()