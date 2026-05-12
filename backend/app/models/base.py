from sqlalchemy.orm import Mapped, mapped_column, declarative_mixin
from sqlalchemy.sql import func
from sqlalchemy import DateTime
from ..db.session import Base
import uuid


@declarative_mixin
class TimestampMixin:
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


def uuid_pk():
    return mapped_column(primary_key=True, default=lambda: str(uuid.uuid4()))
