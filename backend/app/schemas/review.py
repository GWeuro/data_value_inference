from pydantic import BaseModel, Field
from typing import Any, Dict


class CreateReviewRequest(BaseModel):
    project_id: str
    target_type: str = Field(pattern="^(business_brief|data_field|field_tag_suggestion|business_object|opportunity_card|field_requirement|causal_hypothesis|value_estimate|report|asset_disposition)$")
    target_id: str
    target_version_id: str | None = None
    action: str = Field(pattern="^(confirm|edit|reject|merge|split|rollback|request_more_info|mark_as_template)$")
    before_json: Dict[str, Any] = Field(default_factory=dict)
    after_json: Dict[str, Any] = Field(default_factory=dict)
    comment: str = ""
    reviewer_role: str = ""
    review_source: str = "human"
    batch_id: str | None = None


class CreateReviewResponse(BaseModel):
    status: str
    knowledge_updated: bool
    review_id: str | None = None
    target_status: str | None = None
