from sqlalchemy.orm import Session

from app.constants.messages import FavoriteMessage
from app.exceptions.content import ContentNotFoundException
from app.exceptions.favorite import (
    FavoriteAlreadyExistsException,
    FavoriteNotFoundException,
)
from app.models.favorite import Favorite
from app.models.user import User
from app.repositories.content_repository import content_repository
from app.repositories.favorite_repository import (
    favorite_repository,
)


class FavoriteService:

    # -----------------------------
    # Get Favorites
    # -----------------------------

    def get_favorites(
        self,
        db: Session,
        user: User,
    ):
        favorites = favorite_repository.get_by_user(
            db,
            user.id,
        )

        return [
            {
                "id": favorite.id,
                "content_id": favorite.content.id,
                "title": favorite.content.title,
                "content_type": favorite.content.content_type.value,
                "thumbnail_url": favorite.content.thumbnail_url,
            }
            for favorite in favorites
        ]

    # -----------------------------
    # Add Favorite
    # -----------------------------

    def add_favorite(
        self,
        db: Session,
        user: User,
        content_id: int,
    ):
        content = content_repository.get_by_id(
            db,
            content_id,
        )

        if not content:
            raise ContentNotFoundException()

        favorite = favorite_repository.get_by_user_and_content(
            db,
            user.id,
            content_id,
        )

        if favorite:
            raise FavoriteAlreadyExistsException()

        favorite = Favorite(
            user_id=user.id,
            content_id=content_id,
        )

        favorite_repository.create(
            db,
            favorite,
        )

        return {
            "message": FavoriteMessage.ADDED,
        }

    # -----------------------------
    # Remove Favorite
    # -----------------------------

    def remove_favorite(
        self,
        db: Session,
        user: User,
        content_id: int,
    ):
        favorite = favorite_repository.get_by_user_and_content(
            db,
            user.id,
            content_id,
        )

        if not favorite:
            raise FavoriteNotFoundException()

        favorite_repository.delete(
            db,
            favorite,
        )

        return {
            "message": FavoriteMessage.REMOVED,
        }


favorite_service = FavoriteService()