from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Float, ForeignKey, Text, JSON
from .base import Base, TimestampMixin, VersionedProjectObjectMixin, uuid_pk

class BusinessObject(Base, TimestampMixin, VersionedProjectObjectMixin):
    __tablename__ = "business_objects"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="candidate")
    
class OpportunityCard(Base, TimestampMixin, VersionedProjectObjectMixin):
    __tablename__ = "opportunity_cards"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(200))
    business_issue: Mapped[str] = mapped_column(Text, default="")
    responsible_role: Mapped[str] = mapped_column(String(100), default="")
    current_decision: Mapped[str] = mapped_column(Text, default="")
    business_action: Mapped[str] = mapped_column(Text, default="")
    target_kpi: Mapped[str] = mapped_column(Text, default="")
    value_types: Mapped[list] = mapped_column(JSON, default=list)
    referenced_fields: Mapped[list] = mapped_column(JSON, default=list)
    referenced_objects: Mapped[list] = mapped_column(JSON, default=list)
    data_gaps: Mapped[list] = mapped_column(JSON, default=list)
    validation_plan: Mapped[str] = mapped_column(Text, default="")
    score: Mapped[float] = mapped_column(Float, default=0.0)
    generated_by: Mapped[str] = mapped_column(String(50), default="llm")
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
