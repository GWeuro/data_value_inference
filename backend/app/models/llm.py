from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Enum, Text, ForeignKey, Integer
import enum
from .base import Base, TimestampMixin, uuid_pk


class ResultType(str, enum.Enum):
    single_field = "single_field"
    emergent_scenario = "emergent_scenario"
    value_summary = "value_summary"
    project_entry_point = "project_entry_point"


class ResultSource(str, enum.Enum):
    rule = "rule"
    llm = "llm"
    human = "human"
    mixed = "mixed"


class ReviewStatus(str, enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    rejected = "rejected"
    edited = "edited"


class InferenceResult(Base, TimestampMixin):
    __tablename__ = "inference_results"

    id: Mapped[str] = uuid_pk()
    job_id: Mapped[str] = mapped_column(ForeignKey("inference_jobs.id", ondelete="CASCADE"))
    result_type: Mapped[ResultType] = mapped_column(Enum(ResultType))
    payload_json: Mapped[str] = mapped_column(Text)  # JSON string; PG can use JSONB
    confidence: Mapped[float | None] = mapped_column()
    source: Mapped[ResultSource] = mapped_column(Enum(ResultSource), default=ResultSource.mixed)
    review_status: Mapped[ReviewStatus] = mapped_column(Enum(ReviewStatus), default=ReviewStatus.pending)

    job: Mapped["InferenceJob"] = relationship(back_populates="results")
