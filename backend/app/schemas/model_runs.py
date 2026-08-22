from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ..modeling.contracts import SHA256_PATTERN, TaskType


class StrictSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CreateModelRun(StrictSchema):
    project_id: str = Field(min_length=1)
    purpose: Literal["evaluation", "shadow", "production"] = "evaluation"
    worker_profile: Literal[
        "predictive_champion_py311", "tabular_eval_py311", "tabular_gpu_eval_py311"
    ]
    device: Literal["cpu", "cuda"] = "cpu"
    task_type: TaskType
    model_ids: list[str] = Field(min_length=1, max_length=12)
    baseline_model_id: str = Field(min_length=1)
    contract_key: str = Field(min_length=1, max_length=500)
    contract_sha256: str = Field(pattern=SHA256_PATTERN)
    replicate_id: int = Field(default=1, ge=1, le=10)
    config: dict = Field(default_factory=dict)


class CreateCausalRun(StrictSchema):
    project_id: str = Field(min_length=1)
    purpose: Literal["evaluation", "shadow", "production"] = "evaluation"
    contract_key: str = Field(min_length=1, max_length=500)
    contract_sha256: str = Field(pattern=SHA256_PATTERN)
    seed: int = 20260813


class ConfirmCausalEvidence(StrictSchema):
    dag_revision: str = Field(min_length=1)
    simulation_run_id: str = Field(min_length=1)
    gate_snapshot_sha256: str = Field(pattern=SHA256_PATTERN)
    reviewer_role: str = Field(min_length=1, max_length=100)
    comment: str = Field(min_length=1, max_length=2000)


class CapabilityRollbackRequest(StrictSchema):
    project_id: str = Field(min_length=1)
    scope: Literal["champion", "challenger", "causal", "all"]
    reason: str = Field(min_length=1, max_length=2000)


class CapabilityResumeRequest(CapabilityRollbackRequest):
    scope: Literal["champion", "challenger", "causal", "all"]


class MonitoringObservation(StrictSchema):
    project_id: str = Field(min_length=1)
    scope: Literal["champion", "challenger", "causal"]
    prediction_psi: float = Field(default=0, ge=0)
    feature_psi_max: float = Field(default=0, ge=0)
    error_rate: float = Field(default=0, ge=0, le=1)
    calibration_error: float | None = Field(default=None, ge=0)
    timeout_rate: float = Field(default=0, ge=0, le=1)
    disagreement_rate: float | None = Field(default=None, ge=0, le=1)
    task_success_rate: float | None = Field(default=None, ge=0, le=1)
    queue_depth: int | None = Field(default=None, ge=0)
    queue_latency_p95_seconds: float | None = Field(default=None, ge=0)
    run_duration_p95_seconds: float | None = Field(default=None, ge=0)
    retry_rate: float | None = Field(default=None, ge=0, le=1)
    cpu_utilization_ratio: float | None = Field(default=None, ge=0, le=1)
    ram_utilization_ratio: float | None = Field(default=None, ge=0, le=1)
    gpu_utilization_ratio: float | None = Field(default=None, ge=0, le=1)
    vram_utilization_ratio: float | None = Field(default=None, ge=0, le=1)
    oom_rate: float | None = Field(default=None, ge=0, le=1)
    model_load_p95_seconds: float | None = Field(default=None, ge=0)
    model_load_failure_rate: float | None = Field(default=None, ge=0, le=1)
    cache_hit_rate: float | None = Field(default=None, ge=0, le=1)
    schema_violation_rate: float | None = Field(default=None, ge=0, le=1)
    missing_value_rate_delta: float | None = Field(default=None, ge=0, le=1)
    unseen_category_rate: float | None = Field(default=None, ge=0, le=1)
    delayed_label_metric_degradation: float | None = Field(default=None, ge=0)
    subgroup_metric_gap: float | None = Field(default=None, ge=0)
    causal_identification_failure_rate: float | None = Field(default=None, ge=0, le=1)
    causal_refutation_failure_rate: float | None = Field(default=None, ge=0, le=1)
    causal_sensitivity_failure_rate: float | None = Field(default=None, ge=0, le=1)
    agent_causal_guard_hit_rate: float | None = Field(default=None, ge=0, le=1)
    weight_hash_mismatch_rate: float | None = Field(default=None, ge=0, le=1)
    image_digest_mismatch: bool = False
    license_catalog_drift: bool = False
    auto_rollback: bool = True


class RunResponse(StrictSchema):
    id: str
    run_type: Literal["predictive", "causal"]
    project_id: str
    purpose: str
    worker_profile: str
    status: str
    attempts: int
    created_at: datetime
    started_at: datetime | None = None
    heartbeat_at: datetime | None = None
    finished_at: datetime | None = None
    result_summary: dict = Field(default_factory=dict)
    error_code: str | None = None
    error_message: str | None = None
