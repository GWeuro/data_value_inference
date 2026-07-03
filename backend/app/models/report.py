from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, ForeignKey, Text
from .base import Base, TimestampMixin, uuid_pk

class Report(Base, TimestampMixin):
    __tablename__ = "reports"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(50), default="draft")
    
class AssetVersion(Base, TimestampMixin):
    __tablename__ = "asset_versions"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    version_tag: Mapped[str] = mapped_column(String(50))
    asset_data: Mapped[str] = mapped_column(Text) # JSON mapping
