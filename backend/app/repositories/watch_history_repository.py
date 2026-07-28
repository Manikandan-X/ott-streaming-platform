from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload

from app.models.watch_history import WatchHistory
from app.repositories.base_repository import BaseRepository


class WatchHistoryRepository(BaseRepository[WatchHistory]):

    def __init__(self):
        super().__init__(WatchHistory)

    def get_by_user(
        self,
        db: Session,
        user_id: int,
    ):
        return (
            db.query(WatchHistory)
            .options(
                joinedload(
                    WatchHistory.content,
                ),
            )
            .filter(
                WatchHistory.user_id == user_id,
            )
            .order_by(
                WatchHistory.last_watched_at.desc(),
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
            db.query(WatchHistory)
            .options(
                joinedload(
                    WatchHistory.content,
                ),
            )
            .filter(
                WatchHistory.user_id == user_id,
                WatchHistory.content_id == content_id,
            )
            .first()
        )

    def clear_by_user(
        self,
        db: Session,
        user_id: int,
    ):
        (
            db.query(WatchHistory)
            .filter(
                WatchHistory.user_id == user_id,
            )
            .delete(
                synchronize_session=False,
            )
        )

        db.commit()


watch_history_repository = WatchHistoryRepository()