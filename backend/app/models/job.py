from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Enum, ForeignKey, Text
import enum
from .base import Base, TimestampMixin, uuid_pk


class JobStatus(str, enum.Enum):
    created = "created"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
    partial_succeeded = "partial_succeeded"
    reviewed = "reviewed"
    archived = "archived"


class InputType(str, enum.Enum):
    paste = "paste"
    file = "file"


class InferenceJob(Base, TimestampMixin):
    __tablename__ = "inference_jobs"

    id: Mapped[str] = uuid_pk()
    name: Mapped[str] = mapped_column(String(100))
    input_type: Mapped[InputType] = mapped_column(Enum(InputType), default=InputType.paste)
    raw_input: Mapped[str] = mapped_column(Text)
    goals: Mapped[str] = mapped_column(Text, default="[]")  # JSON string for dev; can migrate to JSONB in PG
    scenario_ids: Mapped[str] = mapped_column(Text, default='["base"]')
    status: Mapped[JobStatus] = mapped_column(Enum(JobStatus), default=JobStatus.created)
    field_count: Mapped[int] = mapped_column(Integer, default=0)
    error_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)

    raw_fields: Mapped[list["RawField"]] = relationship(back_populates="job", cascade="all, delete-orphan")
    results: Mapped[list["InferenceResult"]] = relationship(back_populates="job", cascade="all, delete-orphan")


class RawField(Base):
    __tablename__ = "raw_fields"

    id: Mapped[str] = uuid_pk()
    job_id: Mapped[str] = mapped_column(ForeignKey("inference_jobs.id", ondelete="CASCADE"))
    raw_name: Mapped[str] = mapped_column(String(255))
    normalized_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    data_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    position_index: Mapped[int] = mapped_column(Integer, default=0)
    tags: Mapped[str | None] = mapped_column(Text, nullable=True)
    tag_evidence: Mapped[str | None] = mapped_column(Text, nullable=True)

    job: Mapped[InferenceJob] = relationship(back_populates="raw_fields")
