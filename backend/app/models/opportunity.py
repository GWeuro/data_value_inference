from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Float, ForeignKey, Text
from .base import Base, TimestampMixin, uuid_pk

class BusinessObject(Base, TimestampMixin):
    __tablename__ = "business_objects"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="candidate")
    
class OpportunityCard(Base, TimestampMixin):
    __tablename__ = "opportunity_cards"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(200))
    business_issue: Mapped[str] = mapped_column(Text, default="")
    current_decision: Mapped[str] = mapped_column(Text, default="")
    business_action: Mapped[str] = mapped_column(Text, default="")
    target_kpi: Mapped[str] = mapped_column(Text, default="")
    value_types: Mapped[str] = mapped_column(Text, default="[]") # JSON list of strings
    referenced_fields: Mapped[str] = mapped_column(Text, default="[]") # JSON list of strings
    referenced_objects: Mapped[str] = mapped_column(Text, default="[]") # JSON list of strings
    data_gaps: Mapped[str] = mapped_column(Text, default="[]") # JSON string
    review_status: Mapped[str] = mapped_column(String(50), default="pending")
    generated_by: Mapped[str] = mapped_column(String(50), default="llm")
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
