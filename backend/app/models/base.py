from sqlalchemy.orm import Mapped, mapped_column, declarative_mixin
from sqlalchemy.sql import func
from sqlalchemy import DateTime
from ..db.session import Base
import uuid


@declarative_mixin
class TimestampMixin:
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


@declarative_mixin
class VersionedProjectObjectMixin:
    logical_id: Mapped[str] = mapped_column(default=lambda: str(uuid.uuid4()))
    version_no: Mapped[int] = mapped_column(default=1)
    review_status: Mapped[str] = mapped_column(default="draft")
    needs_revalidation: Mapped[bool] = mapped_column(default=False)


def uuid_pk():
    return mapped_column(primary_key=True, default=lambda: str(uuid.uuid4()))
