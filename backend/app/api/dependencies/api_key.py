from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.exceptions.api_key import ApiKeyNotFoundException
from app.models.api_key import ApiKey
from app.repositories.api_key_repository import api_key_repository


def get_valid_api_key(
    x_api_key: str = Header(..., alias="X-API-Key"),
    db: Session = Depends(get_db),
) -> ApiKey:

    api_key = api_key_repository.get_by_api_key(
        db,
        x_api_key,
    )

    if api_key is None:
        raise ApiKeyNotFoundException()

    return api_key