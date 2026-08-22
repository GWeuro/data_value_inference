from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.sql import func

from .base import Base, TimestampMixin, VersionedProjectObjectMixin, uuid_pk


class DataSource(Base, TimestampMixin, VersionedProjectObjectMixin):
    __tablename__ = "data_sources"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(200))
    source_type: Mapped[str] = mapped_column(String(50), default="file")
    isolation_level: Mapped[str] = mapped_column(String(50), default="project")
    import_status: Mapped[str] = mapped_column(String(50), default="draft")
    error_summary: Mapped[dict] = mapped_column(JSON, default=dict)


class DataField(Base, TimestampMixin, VersionedProjectObjectMixin):
    __tablename__ = "data_fields"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    data_source_id: Mapped[str | None] = mapped_column(ForeignKey("data_sources.id", ondelete="SET NULL"), nullable=True)
    raw_name: Mapped[str] = mapped_column(String(255))
    normalized_name: Mapped[str] = mapped_column(String(255), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    data_type: Mapped[str] = mapped_column(String(50), default="")
    sample_values_masked: Mapped[list] = mapped_column(JSON, default=list)
    review_status: Mapped[str] = mapped_column(String(50), default="pending")


class SemanticTag(Base, TimestampMixin):
    __tablename__ = "semantic_tags"

    id: Mapped[str] = uuid_pk()
    code: Mapped[str] = mapped_column(String(50), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text, default="")
    tag_group: Mapped[str] = mapped_column(String(50), default="semantic")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class FieldTagSuggestion(Base, TimestampMixin):
    __tablename__ = "field_tag_suggestions"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    data_field_id: Mapped[str] = mapped_column(ForeignKey("data_fields.id", ondelete="CASCADE"))
    tag_code: Mapped[str] = mapped_column(String(50))
    causal_role: Mapped[str] = mapped_column(String(100), default="")
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    source: Mapped[str] = mapped_column(String(50), default="rule")
    evidence_json: Mapped[dict] = mapped_column(JSON, default=dict)
    review_status: Mapped[str] = mapped_column(String(50), default="pending")


class FieldRequirement(Base, TimestampMixin, VersionedProjectObjectMixin):
    __tablename__ = "field_requirements"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    opportunity_id: Mapped[str | None] = mapped_column(ForeignKey("opportunity_cards.id", ondelete="CASCADE"), nullable=True)
    requirement_type: Mapped[str] = mapped_column(String(50), default="required")
    field_name: Mapped[str] = mapped_column(String(255))
    tag_code: Mapped[str] = mapped_column(String(50), default="")
    status: Mapped[str] = mapped_column(String(50), default="missing")
    rationale: Mapped[str] = mapped_column(Text, default="")


class CausalHypothesis(Base, TimestampMixin, VersionedProjectObjectMixin):
    __tablename__ = "causal_hypotheses"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    opportunity_id: Mapped[str | None] = mapped_column(ForeignKey("opportunity_cards.id", ondelete="CASCADE"), nullable=True)
    hypothesis: Mapped[str] = mapped_column(Text)
    variables_json: Mapped[dict] = mapped_column(JSON, default=dict)
    validation_status: Mapped[str] = mapped_column(String(50), default="hypothesis")
    evidence_level: Mapped[str] = mapped_column(String(50), default="rule_based")


class ValueEstimate(Base, TimestampMixin, VersionedProjectObjectMixin):
    __tablename__ = "value_estimates"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    opportunity_id: Mapped[str | None] = mapped_column(ForeignKey("opportunity_cards.id", ondelete="CASCADE"), nullable=True)
    formula: Mapped[str] = mapped_column(String(100), default="V = A x DeltaP x F x E")
    lower: Mapped[float] = mapped_column(Float, default=0.0)
    upper: Mapped[float] = mapped_column(Float, default=0.0)
    unit: Mapped[str] = mapped_column(String(50), default="")
    variables_json: Mapped[dict] = mapped_column(JSON, default=dict)
    source_json: Mapped[dict] = mapped_column(JSON, default=dict)


class Rule(Base, TimestampMixin):
    __tablename__ = "rules"

    id: Mapped[str] = uuid_pk()
    rule_key: Mapped[str] = mapped_column(String(100), unique=True)
    scenario_id: Mapped[str] = mapped_column(String(100), default="base")
    rule_type: Mapped[str] = mapped_column(String(50), default="semantic")
    version_no: Mapped[int] = mapped_column(Integer, default=1)
    payload_json: Mapped[dict] = mapped_column(JSON, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    target_type: Mapped[str] = mapped_column(String(100))
    target_id: Mapped[str] = mapped_column(String(100))
    target_version_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    action: Mapped[str] = mapped_column(String(50))
    before_json: Mapped[dict] = mapped_column(JSON, default=dict)
    after_json: Mapped[dict] = mapped_column(JSON, default=dict)
    comment: Mapped[str] = mapped_column(Text, default="")
    reviewer_role: Mapped[str] = mapped_column(String(100), default="")
    review_source: Mapped[str] = mapped_column(String(100), default="human")
    batch_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_by: Mapped[str] = mapped_column(String(100), default="system")
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PromptVersion(Base, TimestampMixin):
    __tablename__ = "prompt_versions"

    id: Mapped[str] = uuid_pk()
    prompt_key: Mapped[str] = mapped_column(String(100))
    scenario_id: Mapped[str] = mapped_column(String(100), default="base")
    version_no: Mapped[int] = mapped_column(Integer, default=1)
    content: Mapped[str] = mapped_column(Text)
    schema_json: Mapped[dict] = mapped_column(JSON, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class RuleRun(Base, TimestampMixin):
    __tablename__ = "rule_runs"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    rule_id: Mapped[str | None] = mapped_column(ForeignKey("rules.id", ondelete="SET NULL"), nullable=True)
    rules: Mapped[list] = mapped_column(JSON, default=list)
    input_json: Mapped[dict] = mapped_column(JSON, default=dict)
    output_json: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(50), default="succeeded")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)


class LLMRun(Base, TimestampMixin):
    __tablename__ = "llm_runs"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    prompt_version_id: Mapped[str | None] = mapped_column(ForeignKey("prompt_versions.id", ondelete="SET NULL"), nullable=True)
    provider: Mapped[str] = mapped_column(String(100), default="")
    model: Mapped[str] = mapped_column(String(100), default="")
    input_summary_json: Mapped[dict] = mapped_column(JSON, default=dict)
    output_json: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(50), default="succeeded")
    error_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)


class SimulationRun(Base, TimestampMixin):
    __tablename__ = "simulation_runs"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    opportunity_id: Mapped[str | None] = mapped_column(ForeignKey("opportunity_cards.id", ondelete="CASCADE"), nullable=True)
    rule_id: Mapped[str | None] = mapped_column(ForeignKey("rules.id", ondelete="SET NULL"), nullable=True)
    input_json: Mapped[dict] = mapped_column(JSON, default=dict)
    output_json: Mapped[dict] = mapped_column(JSON, default=dict)
    method_note: Mapped[str] = mapped_column(Text, default="规则型情景模拟，不声明统计因果。")
    status: Mapped[str] = mapped_column(String(50), default="succeeded")


class AssetDisposition(Base, TimestampMixin):
    __tablename__ = "asset_dispositions"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    source_object_type: Mapped[str] = mapped_column(String(100))
    source_object_id: Mapped[str] = mapped_column(String(100))
    asset_type: Mapped[str] = mapped_column(String(100))
    disposition: Mapped[str] = mapped_column(String(50), default="candidate")
    approval_status: Mapped[str] = mapped_column(String(50), default="pending")
    approved_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    asset_version_id: Mapped[str | None] = mapped_column(ForeignKey("asset_versions.id", ondelete="SET NULL"), nullable=True)


class OperationAudit(Base, TimestampMixin):
    __tablename__ = "operation_audits"

    id: Mapped[str] = uuid_pk()
    project_id: Mapped[str | None] = mapped_column(ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    actor: Mapped[str] = mapped_column(String(100), default="system")
    action: Mapped[str] = mapped_column(String(100))
    target_type: Mapped[str] = mapped_column(String(100), default="")
    target_id: Mapped[str] = mapped_column(String(100), default="")
    before_json: Mapped[dict] = mapped_column(JSON, default=dict)
    after_json: Mapped[dict] = mapped_column(JSON, default=dict)
    request_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
