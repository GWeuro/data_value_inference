import pytest

from app.core.errors import APIError
from app.services.llm_gateway import _parse_json_content


def test_parse_json_content_repairs_markdown_fence_and_preamble():
    payload = _parse_json_content('说明文字\n```json\n{"ok": true, "value": 3}\n```')

    assert payload == {"ok": True, "value": 3}


def test_parse_json_content_rejects_non_json():
    with pytest.raises(APIError) as exc:
        _parse_json_content("not a json payload")

    assert exc.value.detail["error"]["code"] == "LLM_JSON_INVALID"
