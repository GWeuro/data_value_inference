from pydantic import BaseModel
from typing import Dict, Any


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Dict[str, Any] | None = None


class ErrorResponse(BaseModel):
    error: ErrorDetail
    request_id: str
