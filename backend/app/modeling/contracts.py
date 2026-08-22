from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


SHA256_PATTERN = r"^(?:sha256:)?[0-9a-f]{64}$"


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class TaskType(str, Enum):
    binary_classification = "binary_classification"
    multiclass_classification = "multiclass_classification"
    regression = "regression"


class PrivacyClass(str, Enum):
    internal = "internal"
    confidential = "confidential"
    restricted = "restricted"


class SplitStrategy(str, Enum):
    time = "time"
    group = "group"
    entity = "entity"
    stratified = "stratified"


class CapabilityStatus(str, Enum):
    license_allowed = "license_allowed"
    evaluation_approved = "evaluation_approved"
    shadow_approved = "shadow_approved"
    production_approved = "production_approved"
    blocked = "blocked"


CAPABILITY_ORDER = {
    CapabilityStatus.license_allowed: 0,
    CapabilityStatus.evaluation_approved: 1,
    CapabilityStatus.shadow_approved: 2,
    CapabilityStatus.production_approved: 3,
    CapabilityStatus.blocked: -1,
}


class TargetContract(StrictModel):
    name: str = Field(min_length=1)
    task_type: TaskType
    definition: str = Field(min_length=1)
    observation_window: str = Field(min_length=1)
    prediction_horizon: str = Field(min_length=1)


class FeatureContract(StrictModel):
    allowed: list[str] = Field(min_length=1)
    forbidden: list[str] = Field(default_factory=list)

    @field_validator("allowed", "forbidden")
    @classmethod
    def unique_nonempty_names(cls, value: list[str]) -> list[str]:
        normalized = [item.strip() for item in value]
        if any(not item for item in normalized):
            raise ValueError("feature names cannot be empty")
        if len(normalized) != len(set(normalized)):
            raise ValueError("feature names must be unique")
        return normalized


class SplitContract(StrictModel):
    strategy: SplitStrategy
    key: str = Field(min_length=1)
    test_size: float = Field(default=0.2, gt=0.0, lt=0.5)
    seeds: list[int] = Field(default_factory=lambda: [11, 23, 37, 53, 71], min_length=2)

    @field_validator("seeds")
    @classmethod
    def unique_seeds(cls, value: list[int]) -> list[int]:
        if len(value) != len(set(value)):
            raise ValueError("split seeds must be unique")
        return value


class EvaluationThresholds(StrictModel):
    primary_metric: str = Field(min_length=1)
    higher_is_better: bool = True
    minimum_detectable_effect: float = Field(gt=0)
    noninferiority_margin: float = Field(ge=0)
    absolute_slo: float | None = None
    max_p95_latency_ms: int = Field(default=30_000, gt=0)
    max_peak_memory_mb: int = Field(default=16_384, gt=0)


class DatasetContract(StrictModel):
    schema_version: Literal["1.0"] = "1.0"
    dataset_id: str = Field(min_length=1)
    snapshot_uri: str = Field(min_length=1)
    snapshot_sha256: str = Field(pattern=SHA256_PATTERN)
    row_unit: str = Field(min_length=1)
    row_count: int = Field(ge=1)
    target: TargetContract
    features: FeatureContract
    subgroup_columns: list[str] = Field(default_factory=list)
    split: SplitContract
    thresholds: EvaluationThresholds
    privacy_class: PrivacyClass
    retention_until: datetime
    owner: str = Field(min_length=1)
    approved_at: datetime

    @model_validator(mode="after")
    def reject_leakage_and_overlap(self) -> "DatasetContract":
        allowed = set(self.features.allowed)
        forbidden = set(self.features.forbidden)
        if self.target.name in allowed:
            raise ValueError("target cannot be included in allowed features")
        if allowed & forbidden:
            raise ValueError("allowed and forbidden features cannot overlap")
        if not set(self.subgroup_columns).issubset(allowed):
            raise ValueError("subgroup columns must also be allowed features")
        if self.split.key == self.target.name:
            raise ValueError("split key cannot be the target")
        if self.row_count < 2:
            raise ValueError("row-level prediction requires at least two rows")
        if self.retention_until <= self.approved_at:
            raise ValueError("retention_until must be later than approved_at")
        return self


class GovernanceRef(StrictModel):
    policy_revision: str = Field(min_length=1)
    capability_status: CapabilityStatus
    approval_id: str = Field(min_length=1)

    @model_validator(mode="after")
    def reject_blocked(self) -> "GovernanceRef":
        if self.capability_status == CapabilityStatus.blocked:
            raise ValueError("blocked capabilities cannot produce accepted evidence")
        return self


class EvidenceDataset(StrictModel):
    snapshot_hash: str = Field(pattern=SHA256_PATTERN)
    row_count: int = Field(ge=1)
    feature_count: int = Field(ge=1)
    split_strategy: SplitStrategy
    test_window: str = Field(min_length=1)


class ModelIdentity(StrictModel):
    model_id: str = Field(min_length=1)
    provider: str = Field(min_length=1)
    package_version: str = Field(min_length=1)
    source_commit: str = Field(min_length=7)
    artifact_sha256: str | None = Field(default=None, pattern=SHA256_PATTERN)
    config_hash: str = Field(pattern=SHA256_PATTERN)


class MetricValue(StrictModel):
    name: str = Field(min_length=1)
    value: float
    ci95: tuple[float, float]

    @model_validator(mode="after")
    def ordered_interval(self) -> "MetricValue":
        if self.ci95[0] > self.ci95[1]:
            raise ValueError("metric confidence interval must be ordered")
        return self


class ModelMetrics(StrictModel):
    primary: MetricValue
    calibration: dict[str, float | None] = Field(default_factory=dict)
    subgroups: list[dict[str, Any]] = Field(default_factory=list)


class ModelComparison(StrictModel):
    baseline_model_id: str = Field(min_length=1)
    baseline_artifact_sha256: str | None = Field(default=None, pattern=SHA256_PATTERN)
    metric_delta: float
    delta_ci95: tuple[float, float]
    noninferiority_pass: bool
    improvement_pass: bool
    absolute_slo_pass: bool | None = None


class UncertaintyEvidence(StrictModel):
    method: str = Field(min_length=1)
    coverage: float | None = Field(default=None, ge=0, le=1)


class AttributionEvidence(StrictModel):
    method: str = Field(min_length=1)
    background_definition: str = Field(min_length=1)
    top_features: list[dict[str, Any]] = Field(default_factory=list)
    causal_interpretation_allowed: Literal[False] = False


class RuntimeEvidence(StrictModel):
    device: Literal["cpu", "cuda"]
    mean_fit_time_ms: float = Field(default=0, ge=0)
    mean_batch_latency_ms: float = Field(default=0, ge=0)
    p95_latency_ms: float = Field(ge=0)
    peak_memory_mb: float = Field(ge=0)


class ProvenanceEvidence(StrictModel):
    code_commit: str = Field(min_length=7)
    environment_lock_hash: str = Field(pattern=SHA256_PATTERN)
    evaluation_protocol_hash: str = Field(pattern=SHA256_PATTERN)
    random_seeds: list[int] = Field(min_length=1)


class ModelEvidence(StrictModel):
    schema_version: Literal["1.0"] = "1.0"
    evidence_id: str = Field(min_length=1)
    status: Literal["accepted", "rejected", "insufficient_data", "failed"]
    governance: GovernanceRef
    task: TargetContract
    dataset: EvidenceDataset
    model: ModelIdentity
    metrics: ModelMetrics | None = None
    comparison: ModelComparison | None = None
    uncertainty: UncertaintyEvidence | None = None
    attributions: AttributionEvidence | None = None
    runtime: RuntimeEvidence | None = None
    provenance: ProvenanceEvidence
    warnings: list[str] = Field(default_factory=list)
    causal_claim_allowed: Literal[False] = False

    @model_validator(mode="after")
    def accepted_requires_complete_evidence(self) -> "ModelEvidence":
        if self.status == "accepted":
            required = (self.metrics, self.comparison, self.runtime)
            if any(item is None for item in required):
                raise ValueError("accepted model evidence requires metrics, comparison, and runtime")
            if CAPABILITY_ORDER[self.governance.capability_status] < CAPABILITY_ORDER[CapabilityStatus.evaluation_approved]:
                raise ValueError("accepted model evidence requires evaluation_approved or higher")
        return self


class CausalQuestion(StrictModel):
    unit: str = Field(min_length=1)
    treatment: str = Field(min_length=1)
    outcome: str = Field(min_length=1)
    estimand: str = Field(min_length=1)
    time_order: str = Field(min_length=1)

    @model_validator(mode="after")
    def treatment_and_outcome_differ(self) -> "CausalQuestion":
        if self.treatment == self.outcome:
            raise ValueError("treatment and outcome must differ")
        return self


class CausalIdentification(StrictModel):
    dag_revision: str = Field(min_length=1)
    strategy: str = Field(min_length=1)
    adjustment_set: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(min_length=1)
    identified: bool


class CausalEstimate(StrictModel):
    method: str = Field(min_length=1)
    value: float
    unit: str = Field(min_length=1)
    confidence_level: float = Field(default=0.95, gt=0, lt=1)
    interval: tuple[float, float]
    sample_size: int = Field(ge=1)

    @model_validator(mode="after")
    def ordered_interval(self) -> "CausalEstimate":
        if self.interval[0] > self.interval[1]:
            raise ValueError("effect interval must be ordered")
        return self


class CausalDiagnostics(StrictModel):
    overlap: dict[str, Any]
    refutations: list[dict[str, Any]] = Field(min_length=2)
    sensitivity: dict[str, Any]


class CausalProvenance(StrictModel):
    dataset_snapshot_hash: str = Field(pattern=SHA256_PATTERN)
    code_commit: str = Field(min_length=7)
    environment_lock_hash: str = Field(pattern=SHA256_PATTERN)
    dowhy_version: str = Field(min_length=1)
    econml_version: str | None = None
    random_seed: int


class HumanReviewEvidence(StrictModel):
    status: Literal["pending", "confirmed", "rejected"]
    review_id: str | None = None
    version_valid: bool = False


class GateEvidence(StrictModel):
    gate_id: str = Field(min_length=1)
    status: Literal["pending", "passed", "blocked"]
    snapshot_sha256: str | None = Field(default=None, pattern=SHA256_PATTERN)
    source_id: str | None = None

    @model_validator(mode="after")
    def passed_gate_requires_immutable_source(self) -> "GateEvidence":
        if self.status == "passed" and (not self.snapshot_sha256 or not self.source_id):
            raise ValueError("passed gate requires snapshot_sha256 and source_id")
        return self


class CausalEvidence(StrictModel):
    schema_version: Literal["1.0"] = "1.0"
    evidence_id: str = Field(min_length=1)
    status: Literal[
        "accepted",
        "not_identified",
        "insufficient_overlap",
        "insufficient_sample",
        "temporal_order_invalid",
        "graph_refutation_failed",
        "sensitivity_too_high",
        "rejected",
        "failed",
    ]
    governance: GovernanceRef
    question: CausalQuestion
    identification: CausalIdentification
    estimate: CausalEstimate | None = None
    diagnostics: CausalDiagnostics | None = None
    provenance: CausalProvenance
    limitations: list[str] = Field(default_factory=list)
    human_review: HumanReviewEvidence
    gate: GateEvidence

    @model_validator(mode="after")
    def accepted_requires_complete_evidence(self) -> "CausalEvidence":
        if self.status == "accepted":
            if not self.identification.identified or self.estimate is None or self.diagnostics is None:
                raise ValueError("accepted causal evidence requires identification, estimate, and diagnostics")
            if CAPABILITY_ORDER[self.governance.capability_status] < CAPABILITY_ORDER[CapabilityStatus.evaluation_approved]:
                raise ValueError("accepted causal evidence requires evaluation_approved or higher")
        return self

    @property
    def causal_language_allowed(self) -> bool:
        return (
            self.status == "accepted"
            and self.governance.capability_status == CapabilityStatus.production_approved
            and self.human_review.status == "confirmed"
            and self.human_review.version_valid
            and self.gate.status == "passed"
        )


def assert_causal_language_allowed(evidence: CausalEvidence) -> None:
    if not evidence.causal_language_allowed:
        raise ValueError(
            "causal wording requires accepted evidence, confirmed version-valid human review, and a passed gate"
        )


class CausalThresholds(StrictModel):
    minimum_sample_size: int = Field(default=500, ge=100)
    minimum_propensity: float = Field(default=0.05, gt=0, lt=0.5)
    maximum_propensity: float = Field(default=0.95, gt=0.5, lt=1)
    minimum_overlap_fraction: float = Field(default=0.9, gt=0, le=1)
    maximum_refuter_relative_change: float = Field(default=0.25, ge=0)
    maximum_unobserved_confounder_relative_change: float = Field(default=0.5, ge=0)

    @model_validator(mode="after")
    def propensity_bounds_are_ordered(self) -> "CausalThresholds":
        if self.minimum_propensity >= self.maximum_propensity:
            raise ValueError("propensity bounds must be ordered")
        return self


class CausalStudyContract(StrictModel):
    schema_version: Literal["1.0"] = "1.0"
    study_id: str = Field(min_length=1)
    snapshot_uri: str = Field(min_length=1)
    snapshot_sha256: str = Field(pattern=SHA256_PATTERN)
    row_count: int = Field(ge=100)
    question: CausalQuestion
    confounders: list[str] = Field(min_length=1)
    effect_modifiers: list[str] = Field(default_factory=list)
    estimator_strategy: Literal["dowhy_only", "dowhy_econml"] = "dowhy_only"
    dag: str = Field(min_length=1)
    dag_revision: str = Field(min_length=1)
    temporal_order_confirmed: bool
    thresholds: CausalThresholds = Field(default_factory=CausalThresholds)
    known_effect_for_synthetic_validation: float | None = None
    privacy_class: PrivacyClass
    retention_until: datetime
    owner: str = Field(min_length=1)
    approved_at: datetime

    @model_validator(mode="after")
    def variables_are_consistent(self) -> "CausalStudyContract":
        variables = self.confounders + self.effect_modifiers
        if len(variables) != len(set(variables)):
            raise ValueError("confounders and effect modifiers must be unique and disjoint")
        if self.question.treatment in variables or self.question.outcome in variables:
            raise ValueError("treatment and outcome cannot be adjustment variables")
        if self.estimator_strategy == "dowhy_econml" and not self.effect_modifiers:
            raise ValueError("dowhy_econml requires at least one declared effect modifier")
        if self.retention_until <= self.approved_at:
            raise ValueError("retention_until must be later than approved_at")
        return self
