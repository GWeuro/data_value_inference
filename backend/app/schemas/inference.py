from pydantic import BaseModel, Field
from typing import Any, List
from ..models.job import JobStatus


class InferenceMetrics(BaseModel):
    field_count: int
    tag_count: int
    scenario_count: int
    avg_confidence: float


class SingleFieldValue(BaseModel):
    raw_field: str
    normalized_meaning: str
    value_tags: List[str]
    potential_use: str
    confidence: float = Field(ge=0, le=1)
    reasoning: str


class EmergentScenario(BaseModel):
    fields: List[str] = Field(min_length=2, max_length=5)
    scenario_name: str
    business_goals: List[str]
    logic: str
    outputs: List[str]
    confidence: float = Field(ge=0, le=1)
    why_combination_matters: str
    data_gaps: List[str]


class InferenceOutput(BaseModel):
    single_field_values: List[SingleFieldValue]
    emergent_scenarios: List[EmergentScenario]
    value_summary: str
    project_entry_points: List[str]


class InferenceResponse(BaseModel):
    job_id: str
    status: JobStatus
    scenario_ids: List[str]
    plugin_trace: List[dict[str, Any]]
    metrics: InferenceMetrics
    single_field_values: List[SingleFieldValue]
    emergent_scenarios: List[EmergentScenario]
    value_summary: str
    project_entry_points: List[str]
