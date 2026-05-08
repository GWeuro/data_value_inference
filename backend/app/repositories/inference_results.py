import json

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.llm import InferenceResult, ResultSource, ResultType
from ..schemas.inference import InferenceOutput


async def replace_inference_results(session: AsyncSession, job_id: str, output: InferenceOutput) -> None:
    await session.execute(delete(InferenceResult).where(InferenceResult.job_id == job_id))

    for value in output.single_field_values:
        session.add(
            InferenceResult(
                job_id=job_id,
                result_type=ResultType.single_field,
                payload_json=json.dumps(value.model_dump(), ensure_ascii=False),
                confidence=value.confidence,
                source=ResultSource.mixed,
            )
        )

    for scenario in output.emergent_scenarios:
        session.add(
            InferenceResult(
                job_id=job_id,
                result_type=ResultType.emergent_scenario,
                payload_json=json.dumps(scenario.model_dump(), ensure_ascii=False),
                confidence=scenario.confidence,
                source=ResultSource.mixed,
            )
        )

    session.add(
        InferenceResult(
            job_id=job_id,
            result_type=ResultType.value_summary,
            payload_json=json.dumps({"value_summary": output.value_summary}, ensure_ascii=False),
            confidence=None,
            source=ResultSource.llm,
        )
    )

    session.add(
        InferenceResult(
            job_id=job_id,
            result_type=ResultType.project_entry_point,
            payload_json=json.dumps({"project_entry_points": output.project_entry_points}, ensure_ascii=False),
            confidence=None,
            source=ResultSource.llm,
        )
    )
