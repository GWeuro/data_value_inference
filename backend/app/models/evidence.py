from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, TimestampMixin, uuid_pk


class ModelRun(Base, TimestampMixin):
    __tablename__ = "model_runs"
    __table_args__ = (
        Index("ix_model_runs_queue", "status", "available_at", "created_at"),
        Index("ix_model_runs_project_created", "project_id", "created_at"),
        Index("ix_model_runs_snapshot_model_status", "data_snapshot_hash", "baseline_model_id", "status"),
    )

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    purpose: Mapped[str] = mapped_column(String(30), default="evaluation")
    worker_profile: Mapped[str] = mapped_column(String(50))
    device: Mapped[str] = mapped_column(String(20), default="cpu")
    task_type: Mapped[str] = mapped_column(String(50))
    model_ids: Mapped[list] = mapped_column(JSON, default=list)
    baseline_model_id: Mapped[str] = mapped_column(String(100))
    data_snapshot_hash: Mapped[str] = mapped_column(String(64))
    idempotency_key: Mapped[str] = mapped_column(String(64), unique=True)
    privacy_class: Mapped[str] = mapped_column(String(30))
    retention_until: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    contract_key: Mapped[str] = mapped_column(String(500))
    contract_sha256: Mapped[str] = mapped_column(String(64))
    config_json: Mapped[dict] = mapped_column(JSON, default=dict)
    governance_revision: Mapped[str] = mapped_column(String(100))
    governance_sha256: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(30), default="queued")
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    available_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    worker_id: Mapped[str | None] = mapped_column(String(200), nullable=True)
    result_summary_json: Mapped[dict] = mapped_column(JSON, default=dict)
    error_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)


class CausalRun(Base, TimestampMixin):
    __tablename__ = "causal_runs"
    __table_args__ = (
        Index("ix_causal_runs_queue", "status", "available_at", "created_at"),
        Index("ix_causal_runs_project_created", "project_id", "created_at"),
        Index("ix_causal_runs_snapshot_status", "data_snapshot_hash", "status"),
    )

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    purpose: Mapped[str] = mapped_column(String(30), default="evaluation")
    worker_profile: Mapped[str] = mapped_column(String(50), default="causal_eval_py311")
    contract_key: Mapped[str] = mapped_column(String(500))
    contract_sha256: Mapped[str] = mapped_column(String(64))
    data_snapshot_hash: Mapped[str] = mapped_column(String(64))
    idempotency_key: Mapped[str] = mapped_column(String(64), unique=True)
    privacy_class: Mapped[str] = mapped_column(String(30))
    retention_until: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    seed: Mapped[int] = mapped_column(Integer, default=20260813)
    governance_revision: Mapped[str] = mapped_column(String(100))
    governance_sha256: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(30), default="queued")
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    available_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    worker_id: Mapped[str | None] = mapped_column(String(200), nullable=True)
    result_summary_json: Mapped[dict] = mapped_column(JSON, default=dict)
    error_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)


class EvidenceArtifact(Base, TimestampMixin):
    __tablename__ = "evidence_artifacts"
    __table_args__ = (
        Index("ix_evidence_artifacts_source", "source_run_type", "source_run_id"),
        Index("ix_evidence_artifacts_project_created", "project_id", "created_at"),
    )

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    source_run_type: Mapped[str] = mapped_column(String(30))
    source_run_id: Mapped[str] = mapped_column(String(36))
    evidence_id: Mapped[str] = mapped_column(String(100), unique=True)
    parent_evidence_id: Mapped[str | None] = mapped_column(String(100), nullable=True, unique=True)
    evidence_type: Mapped[str] = mapped_column(String(30))
    schema_version: Mapped[str] = mapped_column(String(20), default="1.0")
    storage_uri: Mapped[str] = mapped_column(String(1000), unique=True)
    sha256: Mapped[str] = mapped_column(String(64))
    size_bytes: Mapped[int] = mapped_column(Integer)
    policy_revision: Mapped[str] = mapped_column(String(100))
    privacy_class: Mapped[str] = mapped_column(String(30))
    retention_until: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
