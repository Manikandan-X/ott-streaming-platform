from sqlalchemy.orm import Session

from app.models.api_key import ApiKey
from app.repositories.base_repository import BaseRepository


class ApiKeyRepository(BaseRepository):

    def __init__(self):
        super().__init__(ApiKey)

    def get_by_user_id(
        self,
        db: Session,
        user_id: int,
    ) -> ApiKey | None:

        return (
            db.query(ApiKey)
            .filter(ApiKey.user_id == user_id)
            .first()
        )

    def get_by_api_key(
        self,
        db: Session,
        api_key: str,
    ) -> ApiKey | None:

        return (
            db.query(ApiKey)
            .filter(
                ApiKey.api_key == api_key,
                ApiKey.is_active.is_(True),
            )
            .first()
        )


api_key_repository = ApiKeyRepository()