from sqlalchemy.orm import Session
from fastapi import UploadFile

from app.utils.file_upload import save_upload_file

from app.constants.messages import ProfileMessage
from app.exceptions.profile import ProfileNotFoundException
from app.models.user import User
from app.repositories.profile_repository import (
    profile_repository,
)


class ProfileService:

    def get_profile(
        self,
        db: Session,
        current_user: User,
    ):
        user = profile_repository.get_profile(
            db,
            current_user.id,
        )

        if not user:
            raise ProfileNotFoundException()

        return user

    def update_profile(
        self,
        db: Session,
        current_user: User,
        request,
    ):
        user = profile_repository.get_profile(
            db,
            current_user.id,
        )

        if not user:
            raise ProfileNotFoundException()

        user.full_name = request.full_name

        return profile_repository.update_profile(
            db,
            user,
        )

    def update_avatar(
        self,
        db: Session,
        current_user: User,
        avatar: UploadFile,
    ):

        user = profile_repository.get_profile(
            db,
            current_user.id,
        )

        if not user:
            raise ProfileNotFoundException()

        user.avatar_url = save_upload_file(
            avatar,
            "avatars",
        )

        profile_repository.update_profile(
            db,
            user,
        )

        return {
            "message": ProfileMessage.AVATAR_UPDATED,
        }


profile_service = ProfileService()