from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Enum, ForeignKey, Text
import enum
from .base import Base, TimestampMixin, uuid_pk

class ProjectStage(str, enum.Enum):
    brief_draft = "brief_draft"
    brief_confirmed = "brief_confirmed"
    fields_imported = "fields_imported"
    fields_confirmed = "fields_confirmed"
    objects_mapped = "objects_mapped"
    cards_generated = "cards_generated"
    cards_confirmed = "cards_confirmed"
    valuation_done = "valuation_done"
    report_ready = "report_ready"
    closed = "closed"

class DeliveryMode(str, enum.Enum):
    standard = "standard"
    s1_gap = "s1_gap"
    demo = "demo"

class Project(Base, TimestampMixin):
    __tablename__ = "projects"

    id: Mapped[str] = uuid_pk()
    name: Mapped[str] = mapped_column(String(100))
    client_name: Mapped[str] = mapped_column(String(100), default="未知客户")
    industry: Mapped[str] = mapped_column(String(100), default="未知行业")
    delivery_mode: Mapped[str] = mapped_column(Enum(DeliveryMode), default=DeliveryMode.standard)
    stage: Mapped[str] = mapped_column(Enum(ProjectStage), default=ProjectStage.brief_draft)
    owner: Mapped[str] = mapped_column(String(100), default="system")
    
    brief: Mapped["BusinessBrief"] = relationship(back_populates="project", uselist=False, cascade="all, delete-orphan")


class BusinessBrief(Base, TimestampMixin):
    __tablename__ = "business_briefs"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    goal: Mapped[str] = mapped_column(Text, default="")
    target_kpi: Mapped[str] = mapped_column(Text, default="")
    current_decision_process: Mapped[str] = mapped_column(Text, default="")
    decision_frequency: Mapped[str] = mapped_column(String(100), default="")
    cost_of_error: Mapped[str] = mapped_column(Text, default="")
    current_data_sources: Mapped[str] = mapped_column(Text, default="[]")  # JSON string
    contacts: Mapped[str] = mapped_column(Text, default="[]")  # JSON string
    review_status: Mapped[str] = mapped_column(String(50), default="draft")

    project: Mapped[Project] = relationship(back_populates="brief")
