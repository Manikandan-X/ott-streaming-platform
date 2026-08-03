from sqlalchemy import Boolean
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from app.core.database import Base
from app.models.mixins.timestamp_mixin import TimestampMixin


class ReportLog(Base, TimestampMixin):
    __tablename__ = "report_logs"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    report_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    sent_to: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    is_success: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )