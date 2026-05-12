import time
from pathlib import Path
from typing import Any, Dict
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from ..models.job import JobStatus
from ..repositories.inference_results import replace_inference_results
from ..repositories.jobs import get_job_by_id
from ..repositories.raw_fields import replace_raw_fields
from ..schemas.inference import InferenceResponse, InferenceMetrics
from ..services.field_parser import parse_raw_fields
from ..services.rule_engine import suggest_tags, suggest_combinations
from ..services.llm_gateway import PromptPayload, complete_json
from ..services.result_validator import validate_inference_result
from ..core.errors import APIError


PROMPTS_DIR = Path(__file__).resolve().parent.parent / "resources" / "prompts"


def _load_prompt(name: str) -> str:
    path = PROMPTS_DIR / name
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


async def run_inference(job_id: UUID, session: AsyncSession) -> InferenceResponse:
    start = time.time()
    job = await get_job_by_id(session, job_id)
    if not job:
        raise APIError("JOB_NOT_FOUND", "任务不存在", http_status=404)

    job.status = JobStatus.running
    await session.flush()

    # 1. 字段解析
    raw_fields_inputs = parse_raw_fields(job.raw_input)
    field_names = [raw_field.name for raw_field in raw_fields_inputs]
    await replace_raw_fields(session, job.id, field_names)
    job.field_count = len(raw_fields_inputs)
    await session.flush()

    # 2. 规则标签 & 组合候选
    tag_suggestions = suggest_tags(field_names)
    tagged_map: Dict[str, list[str]] = {t.field_name: t.tag_codes for t in tag_suggestions}
    combination_candidates = suggest_combinations(tagged_map)

    rule_candidates = {
        "field_tag_suggestions": [
            {
                "field_name": t.field_name,
                "tag_codes": t.tag_codes,
                "evidence": t.evidence,
                "confidence": t.confidence,
            }
            for t in tag_suggestions
        ],
        "combination_candidates": [
            {
                "required_fields": c.required_fields,
                "rule_id": c.rule_id,
                "rule_name": c.rule_name,
                "business_goals": c.business_goals,
                "base_confidence": c.base_confidence,
            }
            for c in combination_candidates
        ],
    }

    # 3. 构造 Prompt 输入
    raw_fields_payload = [
        {"name": f.name, "description": "", "data_type": "", "sample_values": []}
        for f in raw_fields_inputs
    ]
    payload = PromptPayload(
        task_context={
            "product_name": "数据价值推理引擎",
            "objective": "从字段清单中发现单字段价值和多字段组合涌现场景",
            "domain_policy": "保持通用，不绑定具体行业",
        },
        user_goals=job.goals and __import__("json").loads(job.goals) or [],
        raw_fields=raw_fields_payload,
        rule_candidates=rule_candidates,
        historical_confirmed_cases=[],
    )

    system_prompt = _load_prompt("emergence_v1.md")
    user_prompt_template = _load_prompt("user_prompt_v1.md")
    output_schema_json = _load_prompt("output_schema_v1.json")

    # 4. 调用 LLM / Mock
    try:
        llm_raw = await complete_json(payload, output_schema_json, system_prompt, user_prompt_template)
    except APIError as e:
        job.status = JobStatus.failed
        job.error_code = e.detail["error"]["code"]
        job.error_message = e.detail["error"]["message"]
        await session.flush()
        raise

    # 5. 校验
    output = validate_inference_result(llm_raw)

    # 6. 写入 inference_results（先清空旧结果）
    tag_count = len(output.single_field_values)
    scenario_count = len(output.emergent_scenarios)
    total_conf = sum(value.confidence for value in output.single_field_values)
    total_conf += sum(scenario.confidence for scenario in output.emergent_scenarios)

    await replace_inference_results(session, job.id, output)

    duration_ms = int((time.time() - start) * 1000)
    job.duration_ms = duration_ms
    job.status = JobStatus.succeeded
    await session.flush()

    avg_conf = total_conf / max(tag_count + scenario_count, 1)
    metrics = InferenceMetrics(
        field_count=len(field_names),
        tag_count=tag_count,
        scenario_count=scenario_count,
        avg_confidence=avg_conf,
    )

    return InferenceResponse(
        job_id=str(job.id),
        status=job.status,
        metrics=metrics,
        single_field_values=output.single_field_values,
        emergent_scenarios=output.emergent_scenarios,
        value_summary=output.value_summary,
        project_entry_points=output.project_entry_points,
    )
