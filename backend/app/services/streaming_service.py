from pathlib import Path
from datetime import datetime, timezone

from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.exceptions.content import ContentNotFoundException
from app.exceptions.streaming import (
    ContentFileNotFoundException,
    SubscriptionRequiredException,
    SubscriptionUpgradeRequiredException,
    SubscriptionPausedException,
    SubscriptionExpiredException,
)
from app.models.user import User
from app.constants.enums import SubscriptionStatus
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

        # BUG FIX: this used to call get_active_subscription(), which
        # filters to status == ACTIVE only. That meant a PAUSED,
        # EXPIRED, or CANCELLED subscription would come back as None
        # here -- so every one of those cases fell into the generic
        # "no subscription" branch below, and the specific
        # Paused/Expired/UpgradeRequired exceptions could never fire.
        # get_by_user_id() returns the user's most recent subscription
        # regardless of status, so the checks below can actually
        # distinguish between them.
        subscription = (
            user_subscription_repository.get_by_user_id(
                db,
                user.id,
            )
        )

        if subscription is None:
            raise SubscriptionRequiredException()

        if subscription.status == SubscriptionStatus.CANCELLED:
            raise SubscriptionRequiredException()

        # ----------------------------
        # Expiration Check
        # ----------------------------
        # Runs on every request (not just once) so a subscription that
        # was already flipped to EXPIRED by a previous request still
        # gets the correct EXPIRED message instead of falling through
        # to "subscription required" now that it's reachable at all.

        current_time = datetime.now(
            timezone.utc,
        )

        if subscription.end_date <= current_time:

            if subscription.status != SubscriptionStatus.EXPIRED:

                subscription.status = SubscriptionStatus.EXPIRED

                user_subscription_repository.update(
                    db,
                    subscription,
                )

            raise SubscriptionExpiredException()

        # ----------------------------
        # Pause Check
        # ----------------------------

        if subscription.status == SubscriptionStatus.PAUSED:

            raise SubscriptionPausedException()

        # Tier validation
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
            headers={
                "Cache-Control": "no-store, no-cache, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0",
            },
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
