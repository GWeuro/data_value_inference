from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class BusinessBriefBase(BaseModel):
    goal: str = ""
    target_kpi: str = ""
    current_decision_process: str = ""
    decision_frequency: str = ""
    cost_of_error: str = ""

class BusinessBriefUpdate(BusinessBriefBase):
    pass

class BusinessBriefOut(BusinessBriefBase):
    id: str
    project_id: str
    review_status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ProjectBase(BaseModel):
    name: str = Field(..., max_length=100)
    client_name: str = "未知客户"
    industry: str = "未知行业"
    delivery_mode: str = "standard"

class ProjectCreate(ProjectBase):
    raw_input: Optional[str] = None # Support initial job creation if needed
    goals: Optional[List[str]] = None

class ProjectOut(ProjectBase):
    id: str
    stage: str
    owner: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ProjectListResponse(BaseModel):
    items: List[ProjectOut]
    total: int
    page: int
    page_size: int
