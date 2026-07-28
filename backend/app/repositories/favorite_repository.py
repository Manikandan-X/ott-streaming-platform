from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload

from app.models.favorite import Favorite
from app.repositories.base_repository import BaseRepository


class FavoriteRepository(BaseRepository[Favorite]):

    def __init__(self):
        super().__init__(Favorite)

    def get_by_user(
        self,
        db: Session,
        user_id: int,
    ):
        return (
            db.query(Favorite)
            .options(
                joinedload(Favorite.content)
            )
            .filter(
                Favorite.user_id == user_id,
            )
            .all()
        )

    def get_by_user_and_content(
        self,
        db: Session,
        user_id: int,
        content_id: int,
    ):
        return (
            db.query(Favorite)
            .filter(
                Favorite.user_id == user_id,
                Favorite.content_id == content_id,
            )
            .first()
        )


favorite_repository = FavoriteRepository()