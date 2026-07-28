from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.constants.enums import ContentType
from app.models.content import Content
from app.repositories.base_repository import BaseRepository


class ContentRepository(BaseRepository):

    def __init__(self):
        super().__init__(Content)

    def get_active_content(
        self,
        db: Session,
    ):
        return (
            db.query(Content)
            .filter(Content.is_active.is_(True))
            .all()
        )

    def get_by_type(
        self,
        db: Session,
        content_type: ContentType,
    ):
        return (
            db.query(Content)
            .filter(
                Content.content_type == content_type,
                Content.is_active.is_(True),
            )
            .all()
        )

    def get_by_category(
        self,
        db: Session,
        category_id: int,
    ):
        return (
            db.query(Content)
            .filter(
                Content.category_id == category_id,
                Content.is_active.is_(True),
            )
            .all()
        )

    def get_featured(
        self,
        db: Session,
    ):
        return (
            db.query(Content)
            .filter(
                Content.is_featured.is_(True),
                Content.is_active.is_(True),
            )
            .all()
        )

    def get_trending(
        self,
        db: Session,
    ):
        return (
            db.query(Content)
            .filter(
                Content.is_trending.is_(True),
                Content.is_active.is_(True),
            )
            .all()
        )

    def search(
        self,
        db: Session,
        keyword: str,
    ):
        return (
            db.query(Content)
            .filter(
                Content.is_active.is_(True),
                or_(
                    Content.title.ilike(f"%{keyword}%"),
                    Content.description.ilike(f"%{keyword}%"),
                ),
            )
            .all()
        )


content_repository = ContentRepository()