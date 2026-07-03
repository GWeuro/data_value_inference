from dataclasses import dataclass
from typing import Any, Dict
import json
from json import JSONDecodeError
import re
import httpx
from ..core.config import settings
from ..core.errors import APIError


@dataclass
class PromptPayload:
    task_context: Dict[str, Any]
    user_goals: list[str]
    raw_fields: list[Dict[str, Any]]
    rule_candidates: Dict[str, Any]
    historical_confirmed_cases: list[Dict[str, Any]]
    limix_features: Dict[str, Any] | None = None


async def _call_openai_compatible(json_payload: Dict[str, Any]) -> Dict[str, Any]:
    assert settings.llm_base_url and settings.llm_api_key
    url = settings.llm_base_url.rstrip("/") + "/chat/completions"
    headers = {"Authorization": f"Bearer {settings.llm_api_key}"}
    body = {
        "model": settings.llm_model,
        "temperature": settings.llm_temperature,
        "max_tokens": settings.llm_max_tokens,
        "response_format": {"type": "text"},
        "stream": True,
        "messages": [
            {"role": "system", "content": json_payload["system_prompt"] + "\n不要输出思考过程，不要输出 Markdown，只返回一个 JSON 对象。"},
            {"role": "user", "content": "/no_think\n" + json_payload["user_prompt"]},
        ],
    }
    timeout = settings.llm_timeout_seconds
    async with httpx.AsyncClient(timeout=timeout) as client:
        async with client.stream("POST", url, headers=headers, json=body) as resp:
            resp.raise_for_status()
            content_parts: list[str] = []
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data_line = line.removeprefix("data: ").strip()
                if data_line == "[DONE]":
                    break
                chunk = json.loads(data_line)
                delta = chunk["choices"][0].get("delta", {})
                content_parts.append(delta.get("content") or "")
    content = "".join(content_parts)
    return _parse_json_content(content)


def _parse_json_content(content: str) -> Dict[str, Any]:
    content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()
    if content.startswith("```"):
        content = re.sub(r"^```(?:json)?\s*", "", content)
        content = re.sub(r"\s*```$", "", content).strip()
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        start = content.find("{")
        end = content.rfind("}")
        if start >= 0 and end > start:
            try:
                return json.loads(content[start : end + 1])
            except JSONDecodeError as exc:
                raise APIError(
                    "LLM_JSON_INVALID",
                    "LLM 输出不是完整 JSON，可能是 max_tokens 太小导致被截断",
                    http_status=502,
                    details={"error": str(exc), "content_length": len(content)},
                ) from exc
        raise APIError(
            "LLM_JSON_INVALID",
            "LLM 输出不是 JSON",
            http_status=502,
            details={"content_length": len(content)},
        )


async def complete_json(payload: PromptPayload, output_schema_json: str, system_prompt: str, user_prompt_template: str) -> Dict[str, Any]:
    """Return structured JSON either from mock or real LLM."""
    if settings.llm_provider == "mock":
        fields = [f["name"] for f in payload.raw_fields]
        single_field_values = []
        is_limix_enhanced = bool(payload.limix_features)
        base_confidence = 0.95 if is_limix_enhanced else 0.80

        for name in fields:
            # If limix features are present, the LLM 'knows' more about distribution
            feat_info = payload.limix_features.get(name) if payload.limix_features else None
            reasoning = f"Mock 推理：结合字段名与LimiX结构特征({feat_info})分析得出。" if feat_info else f"Mock 推理：仅通过字段名 {name} 表面分析得出。"

            single_field_values.append(
                {
                    "raw_field": name,
                    "normalized_meaning": name,
                    "value_tags": ["IDENTITY" if any(k in name.lower() for k in ["id", "编号"]) else "STATUS"],
                    "potential_use": f"基于 {name} 做精细化分析" if feat_info else f"基于 {name} 做基础统计与分组分析",
                    "confidence": base_confidence if feat_info else 0.8,
                    "reasoning": reasoning,
                }
            )
        emergent_scenarios = []
        if len(fields) >= 2:
            emergent_scenarios.append(
                {
                    "fields": fields[:3],
                    "scenario_name": "深度融合交叉场景" if is_limix_enhanced else "基础组合场景",
                    "business_goals": payload.user_goals or ["增收"],
                    "logic": "基于LimiX挖掘的非语义字段潜在关联" if is_limix_enhanced else "基于多个字段的组合统计进行业务洞察。",
                    "outputs": ["示例指标A", "示例指标B"],
                    "confidence": 0.9 if is_limix_enhanced else 0.75,
                    "why_combination_matters": "多个字段组合后才具有交叉分析意义。",
                    "data_gaps": [],
                }
            )
        return {
            "single_field_values": single_field_values,
            "emergent_scenarios": emergent_scenarios,
            "value_summary": "使用 LimiX 特征增强后，挖掘出更深层的价值。" if is_limix_enhanced else "基于当前字段清单，初步形成价值分析结果。",
            "project_entry_points": ["示例项目切入点1", "示例项目切入点2"],
        }

    # Real LLM
    import json as _json
    user_prompt = user_prompt_template.replace("{{user_goals_json}}", _json.dumps(payload.user_goals, ensure_ascii=False))
    user_prompt = user_prompt.replace("{{raw_fields_json}}", _json.dumps(payload.raw_fields, ensure_ascii=False))
    user_prompt = user_prompt.replace("{{rule_candidates_json}}", _json.dumps(payload.rule_candidates, ensure_ascii=False))
    user_prompt = user_prompt.replace("{{historical_confirmed_cases_json}}", _json.dumps(payload.historical_confirmed_cases, ensure_ascii=False))
    user_prompt = user_prompt.replace("{{limix_features_json}}", _json.dumps(payload.limix_features, ensure_ascii=False) if payload.limix_features else "无")
    user_prompt = user_prompt.replace("{{output_schema_json}}", output_schema_json)

    request_payload = {
        "system_prompt": system_prompt,
        "user_prompt": user_prompt,
    }
    return await _call_openai_compatible(request_payload)
