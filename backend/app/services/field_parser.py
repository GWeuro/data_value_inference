from typing import List

from data_value_common.components.fields import FieldInfo, parse_raw_fields as common_parse_raw_fields
from data_value_common.core.errors import CommonError

from ..core.errors import APIError


def parse_raw_fields(raw_input: str) -> List[FieldInfo]:
    try:
        fields = common_parse_raw_fields(raw_input)
    except CommonError as exc:
        raise APIError(exc.code, exc.message, details=exc.details) from exc
    if not fields:
        raise APIError("FIELD_INPUT_EMPTY", "字段输入为空")
    if len(fields) < 3:
        raise APIError("FIELD_COUNT_TOO_FEW", "字段少于 3 个", details={"min": 3, "actual": len(fields)})
    if len(fields) > 100:
        raise APIError("FIELD_COUNT_TOO_MANY", "字段超过 100 个", details={"max": 100, "actual": len(fields)})

    return fields
