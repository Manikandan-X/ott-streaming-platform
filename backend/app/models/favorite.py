from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import UniqueConstraint
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.models.mixins.timestamp_mixin import TimestampMixin


class Favorite(Base, TimestampMixin):
    __tablename__ = "favorites"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "content_id",
            name="uq_user_content_favorite",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )

    content_id: Mapped[int] = mapped_column(
        ForeignKey("contents.id"),
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="favorites",
    )

    content = relationship(
        "Content",
        back_populates="favorites",
    )