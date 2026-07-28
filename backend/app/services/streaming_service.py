from pathlib import Path

from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.exceptions.content import ContentNotFoundException
from app.exceptions.streaming import (
    ContentFileNotFoundException,
    SubscriptionRequiredException,
    SubscriptionUpgradeRequiredException,
)
from app.models.user import User
from app.repositories.streaming_repository import streaming_repository
from app.repositories.user_subscription_repository import (
    user_subscription_repository,
)


class StreamingService:

    def _get_content(
        self,
        db: Session,
        content_id: int,
    ):
        content = streaming_repository.get_by_id(
            db,
            content_id,
        )

        if content is None:
            raise ContentNotFoundException()

        if not content.is_active:
            raise ContentNotFoundException()

        return content

    def _validate_subscription(
        self,
        db: Session,
        user: User,
        content,
    ):
        subscription = (
            user_subscription_repository.get_active_subscription(
                db,
                user.id,
            )
        )

        if subscription is None:
            raise SubscriptionRequiredException()

        if (
            subscription.plan.plan_level
            < content.subscription_plan.plan_level
        ):
            raise SubscriptionUpgradeRequiredException()

        return subscription

    def _return_file(
        self,
        file_path: str,
    ):
        base_dir = Path(__file__).resolve().parents[2]

        path = base_dir / file_path

        print("Resolved path:", path)
        print("Exists:", path.exists())

        if not path.exists():
            raise ContentFileNotFoundException()

        return FileResponse(
            path=path,
            filename=path.name,
        )

    # ----------------------------
    # Shared Stream Logic
    # ----------------------------

    def _stream_content(
        self,
        db: Session,
        user: User,
        content_id: int,
    ):

        content = self._get_content(
            db,
            content_id,
        )

        self._validate_subscription(
            db,
            user,
            content,
        )

        return self._return_file(
            content.file_path,
        )

    # ----------------------------
    # Video
    # ----------------------------

    def stream_video(
        self,
        db: Session,
        user: User,
        content_id: int,
    ):
        return self._stream_content(
            db,
            user,
            content_id,
        )

    # ----------------------------
    # Music
    # ----------------------------

    def stream_music(
        self,
        db: Session,
        user: User,
        content_id: int,
    ):
        return self._stream_content(
            db,
            user,
            content_id,
        )

    # ----------------------------
    # Thumbnail
    # ----------------------------

    def stream_thumbnail(
        self,
        db: Session,
        user: User,
        content_id: int,
    ):

        content = self._get_content(
            db,
            content_id,
        )

        self._validate_subscription(
            db,
            user,
            content,
        )

        if content.thumbnail_url is None:
            raise ContentFileNotFoundException()

        return self._return_file(
            content.thumbnail_url,
        )


streaming_service = StreamingService()