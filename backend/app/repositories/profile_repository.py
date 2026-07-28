from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.base_repository import BaseRepository


class ProfileRepository(BaseRepository):

    def __init__(self):

        super().__init__(User)

    def get_profile(
        self,
        db: Session,
        user_id: int,
    ) -> User | None:

        return (
            db.query(User)
            .filter(
                User.id == user_id,
            )
            .first()
        )

    def update_profile(
        self,
        db: Session,
        user: User,
    ) -> User:

        return self.update(
            db,
            user,
        )


profile_repository = ProfileRepository()