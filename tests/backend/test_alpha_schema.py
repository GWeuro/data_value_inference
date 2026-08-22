from app.db.session import Base
import app.models.alpha  # noqa: F401
import app.models.opportunity  # noqa: F401
import app.models.project  # noqa: F401
import app.models.report  # noqa: F401
from pathlib import Path


def test_alpha_schema_tables_are_registered():
    required_tables = {
        "data_sources",
        "data_fields",
        "semantic_tags",
        "field_tag_suggestions",
        "field_requirements",
        "causal_hypotheses",
        "value_estimates",
        "rules",
        "reviews",
        "prompt_versions",
        "rule_runs",
        "llm_runs",
        "simulation_runs",
        "asset_dispositions",
        "operation_audits",
    }

    assert required_tables.issubset(Base.metadata.tables.keys())


def test_versioned_project_objects_have_alpha_version_columns():
    for table_name in [
        "business_briefs",
        "data_sources",
        "data_fields",
        "business_objects",
        "opportunity_cards",
        "reports",
        "field_requirements",
        "causal_hypotheses",
        "value_estimates",
    ]:
        columns = Base.metadata.tables[table_name].columns
        assert "logical_id" in columns
        assert "version_no" in columns
        assert "review_status" in columns
        assert "needs_revalidation" in columns


def test_review_model_has_required_immutable_audit_fields():
    columns = Base.metadata.tables["reviews"].columns

    for column_name in [
        "project_id",
        "target_type",
        "target_id",
        "target_version_id",
        "action",
        "before_json",
        "after_json",
        "comment",
        "reviewer_role",
        "review_source",
        "batch_id",
        "created_by",
        "created_at",
    ]:
        assert column_name in columns


def test_run_records_are_split_by_source():
    assert "rules" in Base.metadata.tables["rule_runs"].columns
    assert "prompt_version_id" in Base.metadata.tables["llm_runs"].columns
    assert "rule_id" in Base.metadata.tables["simulation_runs"].columns


def test_opportunity_card_has_alpha_delivery_fields():
    columns = Base.metadata.tables["opportunity_cards"].columns

    assert "responsible_role" in columns
    assert "validation_plan" in columns
    assert "score" in columns


def test_alpha_migration_adds_missing_review_status_columns():
    migration = Path("alembic/versions/5f4b1c2d3e4a_alpha_schema.py").read_text()

    assert 'add_review_status_column("business_objects")' in migration
    assert 'add_review_status_column("reports")' in migration
    assert 'backfill_version_columns("business_briefs")' in migration
    assert 'backfill_version_columns("opportunity_cards")' in migration
