from dataclasses import dataclass
from typing import Any

from data_value_common.components.prompts import PromptFragment
from data_value_common.components.rules import CombinationRule, TagRule
from data_value_common.core.errors import CommonError
from data_value_common.plugin_api.contract import ScenarioPlugin
from data_value_common.plugin_api.registry import ScenarioRegistry

from ..core.config import settings
from ..core.errors import APIError


@dataclass(frozen=True)
class ScenarioContext:
    scenario_ids: list[str]
    plugins: list[ScenarioPlugin]
    tag_rules: list[TagRule]
    combination_rules: list[CombinationRule]
    prompt_fragments: list[PromptFragment]
    plugin_trace: list[dict[str, Any]]


def parse_enabled_scenarios(raw_value: str | None = None) -> list[str]:
    value = raw_value if raw_value is not None else settings.enabled_scenarios
    scenario_ids = [item.strip() for item in value.split(",") if item.strip()]
    return scenario_ids or ["base"]


def _normalize_requested_scenarios(scenario_ids: list[str] | None) -> list[str]:
    if not scenario_ids:
        return ["base"]
    normalized = []
    seen = set()
    for scenario_id in scenario_ids:
        sid = scenario_id.strip()
        if sid and sid not in seen:
            normalized.append(sid)
            seen.add(sid)
    return normalized or ["base"]


def _load_registry() -> ScenarioRegistry:
    registry = ScenarioRegistry()
    try:
        registry.discover_builtin()
    except CommonError as exc:
        raise APIError(
            exc.code,
            exc.message,
            details=exc.details,
        ) from exc
    return registry


def load_scenario_context(
    scenario_ids: list[str] | None,
    enabled_scenario_ids: list[str] | None = None,
) -> ScenarioContext:
    enabled = enabled_scenario_ids or parse_enabled_scenarios()
    requested = _normalize_requested_scenarios(scenario_ids)
    disabled = [scenario_id for scenario_id in requested if scenario_id not in enabled]
    if disabled:
        raise APIError(
            "SCENARIO_NOT_ENABLED",
            "请求的场景未启用",
            details={"scenario_ids": disabled, "enabled_scenario_ids": enabled},
        )

    registry = _load_registry()
    plugins: list[ScenarioPlugin] = []
    tag_rules: list[TagRule] = []
    combination_rules: list[CombinationRule] = []
    prompt_fragments: list[PromptFragment] = []
    plugin_trace: list[dict[str, Any]] = []

    for scenario_id in requested:
        plugin = registry.get(scenario_id)
        if plugin is None:
            raise APIError(
                "SCENARIO_NOT_FOUND",
                "请求的场景插件不存在",
                details={"scenario_id": scenario_id},
            )

        plugin_tag_rules = plugin.get_tag_rules()
        plugin_combination_rules = plugin.get_combination_rules()
        plugin_prompt_fragments = plugin.get_prompt_fragments()
        plugins.append(plugin)
        tag_rules.extend(plugin_tag_rules)
        combination_rules.extend(plugin_combination_rules)
        prompt_fragments.extend(plugin_prompt_fragments)
        plugin_trace.append(
            {
                "scenario_id": plugin.scenario_id,
                "name": plugin.name,
                "version": plugin.version,
                "tag_rule_count": len(plugin_tag_rules),
                "combination_rule_count": len(plugin_combination_rules),
                "prompt_fragment_count": len(plugin_prompt_fragments),
            }
        )

    return ScenarioContext(
        scenario_ids=requested,
        plugins=plugins,
        tag_rules=tag_rules,
        combination_rules=combination_rules,
        prompt_fragments=prompt_fragments,
        plugin_trace=plugin_trace,
    )
