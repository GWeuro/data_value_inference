"""add governed model and causal evidence runs

Revision ID: 8b7c6d5e4f3a
Revises: 7a6b5c4d3e2f
Create Date: 2026-08-13 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "8b7c6d5e4f3a"
down_revision: Union[str, Sequence[str], None] = "7a6b5c4d3e2f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def run_columns() -> list[sa.Column]:
    return [
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("purpose", sa.String(length=30), nullable=False),
        sa.Column("worker_profile", sa.String(length=50), nullable=False),
        sa.Column("contract_key", sa.String(length=500), nullable=False),
        sa.Column("contract_sha256", sa.String(length=64), nullable=False),
        sa.Column("data_snapshot_hash", sa.String(length=64), nullable=False),
        sa.Column("idempotency_key", sa.String(length=64), nullable=False, unique=True),
        sa.Column("privacy_class", sa.String(length=30), nullable=False),
        sa.Column("retention_until", sa.DateTime(timezone=True), nullable=False),
        sa.Column("governance_revision", sa.String(length=100), nullable=False),
        sa.Column("governance_sha256", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("available_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("heartbeat_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("worker_id", sa.String(length=200), nullable=True),
        sa.Column("result_summary_json", sa.JSON(), nullable=False),
        sa.Column("error_code", sa.String(length=100), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    ]


def upgrade() -> None:
    op.create_table(
        "model_runs",
        *run_columns(),
        sa.Column("device", sa.String(length=20), nullable=False),
        sa.Column("task_type", sa.String(length=50), nullable=False),
        sa.Column("model_ids", sa.JSON(), nullable=False),
        sa.Column("baseline_model_id", sa.String(length=100), nullable=False),
        sa.Column("config_json", sa.JSON(), nullable=False),
    )
    op.create_index("ix_model_runs_queue", "model_runs", ["status", "available_at", "created_at"])
    op.create_index("ix_model_runs_project_created", "model_runs", ["project_id", "created_at"])
    op.create_index(
        "ix_model_runs_snapshot_model_status",
        "model_runs",
        ["data_snapshot_hash", "baseline_model_id", "status"],
    )
    op.create_table(
        "causal_runs",
        *run_columns(),
        sa.Column("seed", sa.Integer(), nullable=False),
    )
    op.create_index("ix_causal_runs_queue", "causal_runs", ["status", "available_at", "created_at"])
    op.create_index("ix_causal_runs_project_created", "causal_runs", ["project_id", "created_at"])
    op.create_index(
        "ix_causal_runs_snapshot_status", "causal_runs", ["data_snapshot_hash", "status"]
    )
    op.create_table(
        "evidence_artifacts",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("source_run_type", sa.String(length=30), nullable=False),
        sa.Column("source_run_id", sa.String(length=36), nullable=False),
        sa.Column("evidence_id", sa.String(length=100), nullable=False, unique=True),
        sa.Column("parent_evidence_id", sa.String(length=100), nullable=True, unique=True),
        sa.Column("evidence_type", sa.String(length=30), nullable=False),
        sa.Column("schema_version", sa.String(length=20), nullable=False),
        sa.Column("storage_uri", sa.String(length=1000), nullable=False, unique=True),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("policy_revision", sa.String(length=100), nullable=False),
        sa.Column("privacy_class", sa.String(length=30), nullable=False),
        sa.Column("retention_until", sa.DateTime(timezone=True), nullable=False),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index(
        "ix_evidence_artifacts_source", "evidence_artifacts", ["source_run_type", "source_run_id"]
    )
    op.create_index(
        "ix_evidence_artifacts_project_created", "evidence_artifacts", ["project_id", "created_at"]
    )


def downgrade() -> None:
    op.drop_index("ix_evidence_artifacts_project_created", table_name="evidence_artifacts")
    op.drop_index("ix_evidence_artifacts_source", table_name="evidence_artifacts")
    op.drop_table("evidence_artifacts")
    op.drop_index("ix_causal_runs_snapshot_status", table_name="causal_runs")
    op.drop_index("ix_causal_runs_project_created", table_name="causal_runs")
    op.drop_index("ix_causal_runs_queue", table_name="causal_runs")
    op.drop_table("causal_runs")
    op.drop_index("ix_model_runs_snapshot_model_status", table_name="model_runs")
    op.drop_index("ix_model_runs_project_created", table_name="model_runs")
    op.drop_index("ix_model_runs_queue", table_name="model_runs")
    op.drop_table("model_runs")
