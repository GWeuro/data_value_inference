import pytest

from app.core.errors import APIError
from app.services.scenario_loader import load_scenario_context


def test_load_scenario_context_defaults_to_base():
    context = load_scenario_context(None, enabled_scenario_ids=["base"])

    assert context.scenario_ids == ["base"]
    assert context.tag_rules
    assert context.combination_rules
    assert context.prompt_fragments
    assert context.plugin_trace == [
        {
            "scenario_id": "base",
            "name": "通用数据价值",
            "version": "1.0",
            "tag_rule_count": len(context.tag_rules),
            "combination_rule_count": len(context.combination_rules),
            "prompt_fragment_count": len(context.prompt_fragments),
        }
    ]


def test_load_scenario_context_rejects_disabled_scenario():
    with pytest.raises(APIError) as exc_info:
        load_scenario_context(["weather"], enabled_scenario_ids=["base"])

    assert exc_info.value.detail["error"]["code"] == "SCENARIO_NOT_ENABLED"


def test_load_scenario_context_rejects_unknown_enabled_scenario():
    with pytest.raises(APIError) as exc_info:
        load_scenario_context(["missing"], enabled_scenario_ids=["base", "missing"])

    assert exc_info.value.detail["error"]["code"] == "SCENARIO_NOT_FOUND"
