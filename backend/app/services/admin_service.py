from sqlalchemy.orm import Session
from fastapi import UploadFile

from app.utils.file_delete import delete_file
from app.constants.enums import ContentType
from app.utils.file_upload import save_upload_file
from app.constants.messages import CommonMessage
from app.constants.messages import ContentMessage
from app.exceptions.content import ContentNotFoundException
from app.exceptions.subscription import SubscriptionPlanNotFoundException
from app.exceptions.user import UserNotFoundException
from app.models.content import Content
from app.models.subscription_plan import SubscriptionPlan
from app.repositories.admin_repository import admin_repository
from app.repositories.content_repository import content_repository
from app.repositories.category_repository import category_repository
from app.repositories.subscription_plan_repository import (
    subscription_plan_repository,
)
from app.repositories.user_repository import user_repository


class AdminService:

    # -----------------------------
    # User Management
    # -----------------------------

    def get_users(
        self,
        db: Session,
    ):
        return user_repository.get_all(db)

    def get_user(
        self,
        db: Session,
        user_id: int,
    ):
        user = user_repository.get_by_id(
            db,
            user_id,
        )

        if not user:
            raise UserNotFoundException()

        return user

    def update_user(
        self,
        db: Session,
        user_id: int,
        request,
    ):
        user = user_repository.get_by_id(
            db,
            user_id,
        )

        if not user:
            raise UserNotFoundException()

        user.full_name = request.full_name
        user.is_active = request.is_active
        user.is_verified = request.is_verified

        return user_repository.update(
            db,
            user,
        )

    def delete_user(
        self,
        db: Session,
        user_id: int,
    ):
        user = user_repository.get_by_id(
            db,
            user_id,
        )

        if not user:
            raise UserNotFoundException()

        user_repository.delete(
            db,
            user,
        )

        return {
            "message": CommonMessage.DELETED,
        }

    # -----------------------------
    # Content Management
    # -----------------------------

    def create_content(
        self,
        db: Session,
        title: str,
        description: str | None,
        content_type: str,
        category_id: int,
        subscription_plan_id: int,
        duration: int,
        release_year: int,
        is_featured: bool,
        is_trending: bool,
        media: UploadFile,
        thumbnail: UploadFile,
    ):

        folder = {
            "MOVIE": "videos",
            "SERIES": "videos",
            "MUSIC": "music",
        }[content_type]

        content = Content(
            title=title,
            description=description,
            content_type=ContentType(content_type),
            category_id=category_id,
            subscription_plan_id=subscription_plan_id,
            thumbnail_url=save_upload_file(
                thumbnail,
                "thumbnails",
            ),
            file_path=save_upload_file(
                media,
                folder,
            ),
            duration=duration,
            release_year=release_year,
            is_featured=is_featured,
            is_trending=is_trending,
        )

        return content_repository.create(
            db,
            content,
        )

    def get_contents(
        self,
        db: Session,
    ):
        return content_repository.get_all(db)

    def get_content(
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

        return content

    def update_content(
        self,
        db: Session,
        content_id: int,
        request,
    ):
        content = content_repository.get_by_id(
            db,
            content_id,
        )

        if not content:
            raise ContentNotFoundException()

        for key, value in request.model_dump().items():
            setattr(content, key, value)

        return content_repository.update(
            db,
            content,
        )
        
    def delete_content(
        self,
        db: Session,
        content_id: int,
    ):

        content = self.get_content(
            db,
            content_id,
        )

        delete_file(
            content.file_path,
        )

        delete_file(
            content.thumbnail_url,
        )

        content_repository.delete(
            db,
            content,
        )

        return {
            "message": ContentMessage.DELETED,
        }

    def enable_content(
        self,
        db: Session,
        content_id: int,
    ):
        content = self.get_content(
            db,
            content_id,
        )

        content.is_active = True

        return content_repository.update(
            db,
            content,
        )

    def disable_content(
        self,
        db: Session,
        content_id: int,
    ):
        content = self.get_content(
            db,
            content_id,
        )

        content.is_active = False

        return content_repository.update(
            db,
            content,
        )

    # -----------------------------
    # Subscription Plans
    # -----------------------------

    def create_plan(
        self,
        db: Session,
        request,
    ):
        plan = SubscriptionPlan(
            **request.model_dump()
        )

        return subscription_plan_repository.create(
            db,
            plan,
        )

    def get_plans(
        self,
        db: Session,
    ):
        return subscription_plan_repository.get_all(
            db,
        )

    def update_plan(
        self,
        db: Session,
        plan_id: int,
        request,
    ):
        plan = subscription_plan_repository.get_by_id(
            db,
            plan_id,
        )

        if not plan:
            raise SubscriptionPlanNotFoundException()

        for key, value in request.model_dump().items():
            setattr(plan, key, value)

        return subscription_plan_repository.update(
            db,
            plan,
        )

    def delete_plan(
        self,
        db: Session,
        plan_id: int,
    ):
        plan = subscription_plan_repository.get_by_id(
            db,
            plan_id,
        )

        if not plan:
            raise SubscriptionPlanNotFoundException()

        subscription_plan_repository.delete(
            db,
            plan,
        )

        return {
            "message": CommonMessage.DELETED,
        }

    # -----------------------------
    # Dashboard
    # -----------------------------

    def dashboard(
        self,
        db: Session,
    ):
        return admin_repository.get_dashboard_statistics(
            db,
        )
        
    def get_categories(
        self,
        db: Session,
    ):
        return category_repository.get_all(
            db,
        )


admin_service = AdminService()