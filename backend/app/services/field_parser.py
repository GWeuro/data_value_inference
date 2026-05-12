from dataclasses import dataclass
from typing import List
import re
from ..core.errors import APIError


@dataclass
class RawFieldInput:
    name: str


SEPARATORS = r"[\n,;；，、]"


def parse_raw_fields(raw_input: str) -> List[RawFieldInput]:
    parts = [p.strip() for p in re.split(SEPARATORS, raw_input) if p.strip()]
    # 去重但保持顺序
    seen = set()
    fields: List[RawFieldInput] = []
    for p in parts:
        if p not in seen:
            seen.add(p)
            fields.append(RawFieldInput(name=p))

    if not fields:
        raise APIError("FIELD_INPUT_EMPTY", "字段输入为空")
    if len(fields) < 3:
        raise APIError("FIELD_COUNT_TOO_FEW", "字段少于 3 个", details={"min": 3, "actual": len(fields)})
    if len(fields) > 100:
        raise APIError("FIELD_COUNT_TOO_MANY", "字段超过 100 个", details={"max": 100, "actual": len(fields)})

    return fields
