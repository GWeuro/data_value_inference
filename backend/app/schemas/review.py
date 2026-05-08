from pydantic import BaseModel, Field
from typing import Any, Dict


class CreateReviewRequest(BaseModel):
    target_type: str = Field(pattern="^(field_tag|scenario|summary)$")
    target_id: str
    action: str = Field(pattern="^(confirm|reject|edit|mark_pending)$")
    after_json: Dict[str, Any] = Field(default_factory=dict)
    comment: str = ""


class CreateReviewResponse(BaseModel):
    status: str
    knowledge_updated: bool
