from sqlalchemy.orm import Session

from app.models.category import Category
from app.repositories.base_repository import BaseRepository


class CategoryRepository(BaseRepository):

    def __init__(self):
        super().__init__(Category)

    def get_active_categories(
        self,
        db: Session,
    ):
        return (
            db.query(Category)
            .filter(Category.is_active.is_(True))
            .all()
        )
        
    def get_all(
        self,
        db: Session,
    ):
        return (
            db.query(
                Category,
            )
            .order_by(
                Category.name,
            )
            .all()
        )


category_repository = CategoryRepository()