from dataclasses import dataclass
from typing import List, Dict, Any
import yaml
from pathlib import Path


@dataclass
class TagSuggestion:
    field_name: str
    tag_codes: List[str]
    evidence: str
    confidence: float


@dataclass
class CombinationCandidate:
    required_fields: List[str]
    rule_id: str
    rule_name: str
    business_goals: List[str]
    base_confidence: float


RULES_DIR = Path(__file__).resolve().parent.parent / "resources" / "rules"


def _load_yaml(name: str) -> Dict[str, Any]:
    path = RULES_DIR / name
    if not path.exists():
        return {"rules": []}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {"rules": []}


def suggest_tags(field_names: List[str]) -> List[TagSuggestion]:
    cfg = _load_yaml("value_tags.yaml")
    rules = cfg.get("rules", [])
    suggestions: List[TagSuggestion] = []
    for field in field_names:
        matched_tags: List[str] = []
        evidences: List[str] = []
        max_conf = 0.0
        for rule in rules:
            any_keywords = rule.get("match", {}).get("any_keywords", [])
            for kw in any_keywords:
                if kw.lower() in field.lower():
                    tag = rule["tag"]
                    matched_tags.append(tag)
                    conf = float(rule.get("confidence", 0.8))
                    if conf > max_conf:
                        max_conf = conf
                    tmpl = rule.get("evidence_template", "")
                    evidences.append(tmpl.format(keyword=kw))
                    break
        if matched_tags:
            suggestions.append(
                TagSuggestion(
                    field_name=field,
                    tag_codes=list(sorted(set(matched_tags))),
                    evidence="; ".join(evidences),
                    confidence=max_conf or 0.8,
                )
            )
    return suggestions


def suggest_combinations(tagged_fields: Dict[str, List[str]]) -> List[CombinationCandidate]:
    cfg = _load_yaml("combination_rules.yaml")
    rules = cfg.get("rules", [])
    candidates: List[CombinationCandidate] = []

    # tagged_fields: field_name -> [tag_codes]
    for rule in rules:
        required = rule.get("required_tags", [])
        optional = rule.get("optional_tags", [])
        candidate_fields: List[str] = []
        for fname, tags in tagged_fields.items():
            if any(t in tags for t in required + optional):
                candidate_fields.append(fname)
        if len(candidate_fields) >= rule.get("field_count_min", 2):
            candidates.append(
                CombinationCandidate(
                    required_fields=candidate_fields[: rule.get("field_count_max", 5)],
                    rule_id=rule.get("id", ""),
                    rule_name=rule.get("name", ""),
                    business_goals=rule.get("business_goals", []),
                    base_confidence=float(rule.get("base_confidence", 0.8)),
                )
            )
    return candidates
