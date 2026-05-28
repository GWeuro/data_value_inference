from app.services.field_parser import parse_raw_fields
from app.services.rule_engine import suggest_tags
from app.workflows.inference_workflow import _load_prompt


def test_parse_raw_fields_supports_common_separators():
    fields = parse_raw_fields("用户ID\n订单状态,金额；城市、手机号")

    assert [field.name for field in fields] == ["用户ID", "订单状态", "金额", "城市", "手机号"]


def test_rule_engine_loads_moved_resources():
    suggestions = suggest_tags(["用户ID", "订单状态", "手机号"])

    assert suggestions
    assert {suggestion.field_name for suggestion in suggestions} == {"用户ID", "订单状态", "手机号"}
    assert all(suggestion.tag_codes for suggestion in suggestions)


def test_workflow_loads_moved_prompt_resources():
    assert _load_prompt("emergence_v1.md")
    assert _load_prompt("user_prompt_v1.md")
    assert _load_prompt("output_schema_v1.json")
