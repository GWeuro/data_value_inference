from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, ForeignKey, Text, JSON
from .base import Base, TimestampMixin, VersionedProjectObjectMixin, uuid_pk

class Report(Base, TimestampMixin, VersionedProjectObjectMixin):
    __tablename__ = "reports"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(50), default="draft")
    admission_result: Mapped[dict] = mapped_column(JSON, default=dict)
    
class AssetVersion(Base, TimestampMixin):
    __tablename__ = "asset_versions"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    version_tag: Mapped[str] = mapped_column(String(50))
    asset_data: Mapped[str] = mapped_column(Text) # JSON mapping
    asset_type: Mapped[str] = mapped_column(String(50), default="unknown")
    source_object_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
