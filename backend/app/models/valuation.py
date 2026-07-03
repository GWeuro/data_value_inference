from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Float, ForeignKey, Text
from .base import Base, TimestampMixin, uuid_pk

class DataGap(Base, TimestampMixin):
    __tablename__ = "data_gaps"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    opportunity_id: Mapped[str] = mapped_column(ForeignKey("opportunity_cards.id", ondelete="CASCADE"), nullable=True)
    need: Mapped[str] = mapped_column(String(200))
    importance: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(50))
    suggestion: Mapped[str] = mapped_column(Text)
    
class ValuationVariable(Base, TimestampMixin):
    __tablename__ = "valuation_variables"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    opportunity_id: Mapped[str] = mapped_column(ForeignKey("opportunity_cards.id", ondelete="CASCADE"), nullable=True)
    variable: Mapped[str] = mapped_column(String(100))
    lower: Mapped[float] = mapped_column(Float)
    upper: Mapped[float] = mapped_column(Float)
    unit: Mapped[str] = mapped_column(String(50))
    source: Mapped[str] = mapped_column(String(200))
