from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from ..models.job import JobStatus
from .inference import SingleFieldValue, EmergentScenario


class CreateJobRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    input_type: str = Field(default="paste")
    raw_input: str = Field(min_length=1)
    goals: List[str] = Field(default_factory=list)
    scenario_ids: List[str] = Field(default_factory=lambda: ["base"])


class CreateJobResponse(BaseModel):
    job_id: str
    status: JobStatus


class JobSummary(BaseModel):
    id: str
    name: str
    status: JobStatus
    field_count: int
    created_at: datetime


class JobListResponse(BaseModel):
    items: List[JobSummary]
    total: int
    page: int
    page_size: int


class JobDetailResponse(JobSummary):
    raw_input: str
    goals: List[str]
    scenario_ids: List[str]
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    single_field_values: Optional[List[SingleFieldValue]] = None
    emergent_scenarios: Optional[List[EmergentScenario]] = None
    value_summary: Optional[str] = None
    project_entry_points: Optional[List[str]] = None
