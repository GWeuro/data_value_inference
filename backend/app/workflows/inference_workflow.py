import json
import time
from pathlib import Path
from typing import Dict
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..models.job import JobStatus
from ..models.project import Project
from ..repositories.inference_results import replace_inference_results
from ..repositories.jobs import get_job_by_id
from ..repositories.raw_fields import replace_raw_fields, update_raw_fields_tags
from ..schemas.inference import InferenceResponse, InferenceMetrics
from ..services.field_parser import parse_raw_fields
from ..services.rule_engine import suggest_tags, suggest_combinations
from ..services.scenario_loader import load_scenario_context
from ..services.llm_gateway import PromptPayload, complete_json
from ..services.agent_evidence import ensure_agent_output_is_causal_safe, load_project_agent_evidence
from ..services.result_validator import validate_inference_result
from ..core.config import settings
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
    job.error_code = None
    job.error_message = None
    await session.flush()

    try:
        scenario_ids = job.scenario_ids or ["base"]
        scenario_context = load_scenario_context(scenario_ids)

        # 1. 字段解析
        raw_fields_inputs = parse_raw_fields(job.raw_input)
        field_names = [raw_field.name for raw_field in raw_fields_inputs]
        await replace_raw_fields(session, job.id, field_names)
        job.field_count = len(raw_fields_inputs)
        await session.flush()

        # 2. 规则标签 & 组合候选
        tag_suggestions = suggest_tags(field_names, scenario_context.tag_rules)
        tagged_map: Dict[str, list[str]] = {t.field_name: t.tag_codes for t in tag_suggestions}
        combination_candidates = suggest_combinations(tagged_map, scenario_context.combination_rules)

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
        model_evidence: list[dict] = []
        causal_evidence: list[dict] = []
        if settings.model_capabilities_enabled or settings.causal_capabilities_enabled:
            project_id = await session.scalar(
                select(Project.id).where(Project.id == str(job.id))
            )
            if project_id is not None:
                model_evidence, causal_evidence = await load_project_agent_evidence(
                    session, project_id
                )
        payload = PromptPayload(
            task_context={
                "product_name": "数据价值推理引擎",
                "objective": "从字段清单中发现单字段价值和多字段组合涌现场景",
                "domain_policy": "保持通用，不绑定具体行业",
                "scenario_ids": scenario_context.scenario_ids,
            },
            user_goals=job.goals or [],
            raw_fields=raw_fields_payload,
            rule_candidates=rule_candidates,
            historical_confirmed_cases=[],
            model_evidence=model_evidence,
            causal_evidence=causal_evidence,
        )

        common_prompt = "\n\n".join(fragment.content for fragment in scenario_context.prompt_fragments)
        system_prompt = _load_prompt("emergence_v1.md")
        if common_prompt:
            system_prompt = f"{system_prompt}\n\n{common_prompt}"
        user_prompt_template = _load_prompt("user_prompt_v1.md")
        output_schema_json = _load_prompt("output_schema_v1.json")

        # 4. 调用 LLM / Mock
        llm_raw = await complete_json(payload, output_schema_json, system_prompt, user_prompt_template)
        ensure_agent_output_is_causal_safe(llm_raw, payload.causal_evidence)
    except APIError as e:
        job.status = JobStatus.failed
        job.error_code = e.detail["error"]["code"]
        job.error_message = e.detail["error"]["message"]
        job.duration_ms = int((time.time() - start) * 1000)
        await session.flush()
        raise

    # 5. 校验
    try:
        output = validate_inference_result(llm_raw)
    except APIError as e:
        job.status = JobStatus.failed
        job.error_code = e.detail["error"]["code"]
        job.error_message = e.detail["error"]["message"]
        job.duration_ms = int((time.time() - start) * 1000)
        await session.flush()
        raise

    # 6. 写入 inference_results（先清空旧结果）
    tag_count = len(output.single_field_values)
    scenario_count = len(output.emergent_scenarios)
    total_conf = sum(value.confidence for value in output.single_field_values)
    total_conf += sum(scenario.confidence for scenario in output.emergent_scenarios)

    await replace_inference_results(session, job.id, output)
    await update_raw_fields_tags(session, job.id, output.single_field_values)

    duration_ms = int((time.time() - start) * 1000)
    job.duration_ms = duration_ms
    job.status = JobStatus.succeeded
    job.error_code = None
    job.error_message = None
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
        scenario_ids=scenario_context.scenario_ids,
        plugin_trace=scenario_context.plugin_trace,
        metrics=metrics,
        single_field_values=output.single_field_values,
        emergent_scenarios=output.emergent_scenarios,
        value_summary=output.value_summary,
        project_entry_points=output.project_entry_points,
    )
