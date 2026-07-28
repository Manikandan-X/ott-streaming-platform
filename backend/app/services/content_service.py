from sqlalchemy.orm import Session

from app.constants.enums import ContentType
from app.exceptions.content import ContentNotFoundException
from app.repositories.content_repository import content_repository


class ContentService:

    def _map_content(self, content):

        return {
            "id": content.id,
            "title": content.title,
            "description": content.description,
            "content_type": content.content_type,
            "category_id": content.category.id,
            "category_name": content.category.name,
            "subscription_plan_id": content.subscription_plan.id,
            "subscription_plan_name": content.subscription_plan.name,
            "thumbnail_url": content.thumbnail_url,
            "duration": content.duration,
            "release_year": content.release_year,
            "is_featured": content.is_featured,
            "is_trending": content.is_trending,
        }

    def get_all(
        self,
        db: Session,
    ):

        contents = content_repository.get_active_content(db)

        return [
            self._map_content(content)
            for content in contents
        ]

    def get_movies(
        self,
        db: Session,
    ):

        contents = content_repository.get_by_type(
            db,
            ContentType.MOVIE,
        )

        return [
            self._map_content(content)
            for content in contents
        ]

    def get_series(
        self,
        db: Session,
    ):

        contents = content_repository.get_by_type(
            db,
            ContentType.SERIES,
        )

        return [
            self._map_content(content)
            for content in contents
        ]

    def get_music(
        self,
        db: Session,
    ):

        contents = content_repository.get_by_type(
            db,
            ContentType.MUSIC,
        )

        return [
            self._map_content(content)
            for content in contents
        ]

    def get_by_category(
        self,
        db: Session,
        category_id: int,
    ):

        contents = content_repository.get_by_category(
            db,
            category_id,
        )

        return [
            self._map_content(content)
            for content in contents
        ]

    def get_by_id(
        self,
        db: Session,
        content_id: int,
    ):

        content = content_repository.get_by_id(
            db,
            content_id,
        )

        if not content:
            raise ContentNotFoundException()

        return self._map_content(content)

    def search(
        self,
        db: Session,
        keyword: str,
    ):

        contents = content_repository.search(
            db,
            keyword,
        )

        return [
            self._map_content(content)
            for content in contents
        ]

    def get_featured(
        self,
        db: Session,
    ):

        contents = content_repository.get_featured(db)

        return [
            self._map_content(content)
            for content in contents
        ]

    def get_trending(
        self,
        db: Session,
    ):

        contents = content_repository.get_trending(db)

        return [
            self._map_content(content)
            for content in contents
        ]


content_service = ContentService()