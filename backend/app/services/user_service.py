from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.exceptions.auth import EmailAlreadyExistsException
from app.models.user import User
from app.repositories.user_repository import user_repository
from app.schemas.user import UserCreate
from app.core.security import hash_password, verify_password
from app.exceptions.auth import (
    CurrentPasswordIncorrectException,
    NewPasswordSameException,
)

class UserService:

    def register_user(
        self,
        db: Session,
        user_data: UserCreate,
    ) -> User:

        if user_repository.email_exists(db, user_data.email):
            raise EmailAlreadyExistsException()

        new_user = User(
            full_name=user_data.full_name,
            email=user_data.email,
            password_hash=hash_password(user_data.password),
        )

        return user_repository.create(db, new_user)

    def get_user_by_email(
        self,
        db: Session,
        email: str,
    ) -> User | None:
        return user_repository.get_by_email(db, email)

    def get_user_by_id(
        self,
        db: Session,
        user_id: int,
    ) -> User | None:
        return user_repository.get_by_id(db, user_id)
    
    def change_password(
        self,
        db: Session,
        current_user: User,
        current_password: str,
        new_password: str,
    ) -> None:

        if not verify_password(
            current_password,
            current_user.password_hash,
        ):
            raise CurrentPasswordIncorrectException()

        if current_password == new_password:
            raise NewPasswordSameException()

        current_user.password_hash = hash_password(new_password)

        db.commit()
        db.refresh(current_user)


user_service = UserService()