from typing import Dict, List

from data_value_common.components.rules import (
    CombinationCandidate,
    CombinationRule,
    TagRule,
    TagSuggestion,
    suggest_combinations as common_suggest_combinations,
    suggest_tags as common_suggest_tags,
)

from .scenario_loader import load_scenario_context


def suggest_tags(field_names: List[str], tag_rules: List[TagRule] | None = None) -> List[TagSuggestion]:
    rules = tag_rules
    if rules is None:
        rules = load_scenario_context(["base"]).tag_rules
    return common_suggest_tags(field_names, rules)


def suggest_combinations(
    tagged_fields: Dict[str, List[str]],
    combination_rules: List[CombinationRule] | None = None,
) -> List[CombinationCandidate]:
    rules = combination_rules
    if rules is None:
        rules = load_scenario_context(["base"]).combination_rules
    return common_suggest_combinations(tagged_fields, rules)
