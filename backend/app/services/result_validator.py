from typing import Dict, Any
from pydantic import ValidationError
from ..schemas.inference import InferenceOutput
from ..core.errors import APIError


def validate_inference_result(payload: Dict[str, Any]) -> InferenceOutput:
    try:
        return InferenceOutput.model_validate(payload)
    except ValidationError as e:
        raise APIError(
            "LLM_SCHEMA_INVALID",
            "LLM 输出结构不符合预期",
            details={"errors": e.errors()},
        )
