"""alpha schema

Revision ID: 5f4b1c2d3e4a
Revises: 25110fb006f3
Create Date: 2026-07-07 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "5f4b1c2d3e4a"
down_revision: Union[str, Sequence[str], None] = "25110fb006f3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


version_columns = [
    sa.Column("logical_id", sa.String(), nullable=True),
    sa.Column("version_no", sa.Integer(), nullable=True),
    sa.Column("needs_revalidation", sa.Boolean(), nullable=True),
]


def add_version_columns(table_name: str) -> None:
    with op.batch_alter_table(table_name) as batch_op:
        for column in version_columns:
            batch_op.add_column(column.copy())


def drop_version_columns(table_name: str) -> None:
    with op.batch_alter_table(table_name) as batch_op:
        batch_op.drop_column("needs_revalidation")
        batch_op.drop_column("version_no")
        batch_op.drop_column("logical_id")


def add_review_status_column(table_name: str) -> None:
    with op.batch_alter_table(table_name) as batch_op:
        batch_op.add_column(sa.Column("review_status", sa.String(), nullable=True))


def drop_review_status_column(table_name: str) -> None:
    with op.batch_alter_table(table_name) as batch_op:
        batch_op.drop_column("review_status")


def backfill_version_columns(table_name: str) -> None:
    op.execute(
        sa.text(
            f"""
            UPDATE {table_name}
            SET logical_id = COALESCE(logical_id, id),
                version_no = COALESCE(version_no, 1),
                review_status = COALESCE(review_status, 'draft'),
                needs_revalidation = COALESCE(needs_revalidation, false)
            """
        )
    )


def upgrade() -> None:
    add_version_columns("business_briefs")
    backfill_version_columns("business_briefs")
    add_version_columns("business_objects")
    add_review_status_column("business_objects")
    backfill_version_columns("business_objects")
    add_version_columns("opportunity_cards")
    backfill_version_columns("opportunity_cards")
    add_version_columns("reports")
    add_review_status_column("reports")
    backfill_version_columns("reports")
    with op.batch_alter_table("opportunity_cards") as batch_op:
        batch_op.add_column(sa.Column("responsible_role", sa.String(length=100), nullable=True))
        batch_op.add_column(sa.Column("validation_plan", sa.Text(), nullable=True))
        batch_op.add_column(sa.Column("score", sa.Float(), nullable=True))
    with op.batch_alter_table("reports") as batch_op:
        batch_op.add_column(sa.Column("admission_result", sa.JSON(), nullable=True))
    with op.batch_alter_table("asset_versions") as batch_op:
        batch_op.add_column(sa.Column("asset_type", sa.String(length=50), nullable=True))
        batch_op.add_column(sa.Column("source_object_id", sa.String(length=100), nullable=True))
        batch_op.add_column(sa.Column("approved_by", sa.String(length=100), nullable=True))

    op.create_table(
        "data_sources",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("source_type", sa.String(length=50), nullable=False),
        sa.Column("isolation_level", sa.String(length=50), nullable=False),
        sa.Column("import_status", sa.String(length=50), nullable=False),
        sa.Column("error_summary", sa.JSON(), nullable=False),
        sa.Column("logical_id", sa.String(), nullable=False),
        sa.Column("version_no", sa.Integer(), nullable=False),
        sa.Column("review_status", sa.String(), nullable=False),
        sa.Column("needs_revalidation", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "data_fields",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("data_source_id", sa.String(), sa.ForeignKey("data_sources.id", ondelete="SET NULL"), nullable=True),
        sa.Column("raw_name", sa.String(length=255), nullable=False),
        sa.Column("normalized_name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("data_type", sa.String(length=50), nullable=False),
        sa.Column("sample_values_masked", sa.JSON(), nullable=False),
        sa.Column("review_status", sa.String(length=50), nullable=False),
        sa.Column("logical_id", sa.String(), nullable=False),
        sa.Column("version_no", sa.Integer(), nullable=False),
        sa.Column("needs_revalidation", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "semantic_tags",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("code", sa.String(length=50), nullable=False, unique=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("tag_group", sa.String(length=50), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "field_tag_suggestions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("data_field_id", sa.String(), sa.ForeignKey("data_fields.id", ondelete="CASCADE"), nullable=False),
        sa.Column("tag_code", sa.String(length=50), nullable=False),
        sa.Column("causal_role", sa.String(length=100), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("source", sa.String(length=50), nullable=False),
        sa.Column("evidence_json", sa.JSON(), nullable=False),
        sa.Column("review_status", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "field_requirements",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("opportunity_id", sa.String(), sa.ForeignKey("opportunity_cards.id", ondelete="CASCADE"), nullable=True),
        sa.Column("requirement_type", sa.String(length=50), nullable=False),
        sa.Column("field_name", sa.String(length=255), nullable=False),
        sa.Column("tag_code", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.Column("logical_id", sa.String(), nullable=True),
        sa.Column("version_no", sa.Integer(), nullable=True),
        sa.Column("review_status", sa.String(), nullable=True),
        sa.Column("needs_revalidation", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "causal_hypotheses",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("opportunity_id", sa.String(), sa.ForeignKey("opportunity_cards.id", ondelete="CASCADE"), nullable=True),
        sa.Column("hypothesis", sa.Text(), nullable=False),
        sa.Column("variables_json", sa.JSON(), nullable=False),
        sa.Column("validation_status", sa.String(length=50), nullable=False),
        sa.Column("evidence_level", sa.String(length=50), nullable=False),
        sa.Column("logical_id", sa.String(), nullable=True),
        sa.Column("version_no", sa.Integer(), nullable=True),
        sa.Column("review_status", sa.String(), nullable=True),
        sa.Column("needs_revalidation", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "value_estimates",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("opportunity_id", sa.String(), sa.ForeignKey("opportunity_cards.id", ondelete="CASCADE"), nullable=True),
        sa.Column("formula", sa.String(length=100), nullable=False),
        sa.Column("lower", sa.Float(), nullable=False),
        sa.Column("upper", sa.Float(), nullable=False),
        sa.Column("unit", sa.String(length=50), nullable=False),
        sa.Column("variables_json", sa.JSON(), nullable=False),
        sa.Column("source_json", sa.JSON(), nullable=False),
        sa.Column("logical_id", sa.String(), nullable=True),
        sa.Column("version_no", sa.Integer(), nullable=True),
        sa.Column("review_status", sa.String(), nullable=True),
        sa.Column("needs_revalidation", sa.Boolean(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "rules",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("rule_key", sa.String(length=100), nullable=False, unique=True),
        sa.Column("scenario_id", sa.String(length=100), nullable=False),
        sa.Column("rule_type", sa.String(length=50), nullable=False),
        sa.Column("version_no", sa.Integer(), nullable=False),
        sa.Column("payload_json", sa.JSON(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "reviews",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("target_type", sa.String(length=100), nullable=False),
        sa.Column("target_id", sa.String(length=100), nullable=False),
        sa.Column("target_version_id", sa.String(length=100), nullable=True),
        sa.Column("action", sa.String(length=50), nullable=False),
        sa.Column("before_json", sa.JSON(), nullable=False),
        sa.Column("after_json", sa.JSON(), nullable=False),
        sa.Column("comment", sa.Text(), nullable=False),
        sa.Column("reviewer_role", sa.String(length=100), nullable=False),
        sa.Column("review_source", sa.String(length=100), nullable=False),
        sa.Column("batch_id", sa.String(length=100), nullable=True),
        sa.Column("created_by", sa.String(length=100), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "prompt_versions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("prompt_key", sa.String(length=100), nullable=False),
        sa.Column("scenario_id", sa.String(length=100), nullable=False),
        sa.Column("version_no", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("schema_json", sa.JSON(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "rule_runs",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("rule_id", sa.String(), sa.ForeignKey("rules.id", ondelete="SET NULL"), nullable=True),
        sa.Column("rules", sa.JSON(), nullable=False),
        sa.Column("input_json", sa.JSON(), nullable=False),
        sa.Column("output_json", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "llm_runs",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("prompt_version_id", sa.String(), sa.ForeignKey("prompt_versions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("model", sa.String(length=100), nullable=False),
        sa.Column("input_summary_json", sa.JSON(), nullable=False),
        sa.Column("output_json", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("error_code", sa.String(length=100), nullable=True),
        sa.Column("retry_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "simulation_runs",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("opportunity_id", sa.String(), sa.ForeignKey("opportunity_cards.id", ondelete="CASCADE"), nullable=True),
        sa.Column("rule_id", sa.String(), sa.ForeignKey("rules.id", ondelete="SET NULL"), nullable=True),
        sa.Column("input_json", sa.JSON(), nullable=False),
        sa.Column("output_json", sa.JSON(), nullable=False),
        sa.Column("method_note", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "asset_dispositions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("source_object_type", sa.String(length=100), nullable=False),
        sa.Column("source_object_id", sa.String(length=100), nullable=False),
        sa.Column("asset_type", sa.String(length=100), nullable=False),
        sa.Column("disposition", sa.String(length=50), nullable=False),
        sa.Column("approval_status", sa.String(length=50), nullable=False),
        sa.Column("approved_by", sa.String(length=100), nullable=True),
        sa.Column("asset_version_id", sa.String(), sa.ForeignKey("asset_versions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "operation_audits",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id", ondelete="SET NULL"), nullable=True),
        sa.Column("actor", sa.String(length=100), nullable=False),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("target_type", sa.String(length=100), nullable=False),
        sa.Column("target_id", sa.String(length=100), nullable=False),
        sa.Column("before_json", sa.JSON(), nullable=False),
        sa.Column("after_json", sa.JSON(), nullable=False),
        sa.Column("request_id", sa.String(length=100), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    for table_name in [
        "operation_audits",
        "asset_dispositions",
        "simulation_runs",
        "llm_runs",
        "rule_runs",
        "prompt_versions",
        "reviews",
        "rules",
        "value_estimates",
        "causal_hypotheses",
        "field_requirements",
        "field_tag_suggestions",
        "semantic_tags",
        "data_fields",
        "data_sources",
    ]:
        op.drop_table(table_name)
    with op.batch_alter_table("asset_versions") as batch_op:
        batch_op.drop_column("approved_by")
        batch_op.drop_column("source_object_id")
        batch_op.drop_column("asset_type")
    with op.batch_alter_table("reports") as batch_op:
        batch_op.drop_column("admission_result")
    with op.batch_alter_table("opportunity_cards") as batch_op:
        batch_op.drop_column("score")
        batch_op.drop_column("validation_plan")
        batch_op.drop_column("responsible_role")
    drop_version_columns("reports")
    drop_review_status_column("reports")
    drop_version_columns("opportunity_cards")
    drop_version_columns("business_objects")
    drop_review_status_column("business_objects")
    drop_version_columns("business_briefs")
