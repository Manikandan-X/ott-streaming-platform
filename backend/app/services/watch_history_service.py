from sqlalchemy.orm import Session

from app.constants.messages import WatchHistoryMessage
from app.exceptions.content import ContentNotFoundException
from app.models.user import User
from app.models.watch_history import WatchHistory
from app.repositories.content_repository import content_repository
from app.repositories.watch_history_repository import (
    watch_history_repository,
)


class WatchHistoryService:

    # -----------------------------
    # Get Watch History
    # -----------------------------

    def get_history(
        self,
        db: Session,
        user: User,
    ):
        history = watch_history_repository.get_by_user(
            db,
            user.id,
        )

        return [
            {
                "id": item.id,
                "content_id": item.content.id,
                "title": item.content.title,
                "content_type": item.content.content_type.value,
                "thumbnail_url": item.content.thumbnail_url,
                "watched_duration": item.watched_duration,
                "completed": item.completed,
                "last_watched_at": item.last_watched_at,
            }
            for item in history
        ]

    # -----------------------------
    # Record Watch History
    # -----------------------------

    def record_history(
        self,
        db: Session,
        user: User,
        request,
    ):
        content = content_repository.get_by_id(
            db,
            request.content_id,
        )

        if not content:
            raise ContentNotFoundException()

        history = watch_history_repository.get_by_user_and_content(
            db,
            user.id,
            request.content_id,
        )

        # Update existing record
        if history:
            history.watched_duration = request.watched_duration
            history.completed = request.completed

            watch_history_repository.update(
                db,
                history,
            )

            return {
                "message": WatchHistoryMessage.RECORDED,
            }

        # Create new record
        history = WatchHistory(
            user_id=user.id,
            content_id=request.content_id,
            watched_duration=request.watched_duration,
            completed=request.completed,
        )

        watch_history_repository.create(
            db,
            history,
        )

        return {
            "message": WatchHistoryMessage.RECORDED,
        }

    # -----------------------------
    # Clear Watch History
    # -----------------------------

    def clear_history(
        self,
        db: Session,
        user: User,
    ):
        watch_history_repository.clear_by_user(
            db,
            user.id,
        )

        return {
            "message": WatchHistoryMessage.CLEARED,
        }


watch_history_service = WatchHistoryService()