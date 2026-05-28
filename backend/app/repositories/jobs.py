import json
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models.job import InferenceJob, JobStatus
from ..schemas.job import CreateJobRequest, JobDetailResponse, JobListResponse, JobSummary


async def create_job(session: AsyncSession, payload: CreateJobRequest) -> InferenceJob:
    job = InferenceJob(
        name=payload.name,
        input_type=payload.input_type,
        raw_input=payload.raw_input,
        goals=json.dumps(payload.goals, ensure_ascii=False),
        scenario_ids=json.dumps(payload.scenario_ids or ["base"], ensure_ascii=False),
    )
    session.add(job)
    await session.flush()
    await session.refresh(job)
    return job


async def list_jobs(
    session: AsyncSession,
    page: int,
    page_size: int,
    status: JobStatus | None = None,
) -> JobListResponse:
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 20

    query = select(InferenceJob)
    if status is not None:
        query = query.where(InferenceJob.status == status)

    total = (await session.execute(query)).scalars().unique().all()
    total_count = len(total)
    rows_query = query.order_by(InferenceJob.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    rows = (await session.execute(rows_query)).scalars().all()
    items = [
        JobSummary(
            id=str(job.id),
            name=job.name,
            status=job.status,
            field_count=job.field_count,
            created_at=job.created_at,
        )
        for job in rows
    ]
    return JobListResponse(items=items, total=total_count, page=page, page_size=page_size)

async def get_job_by_id(session: AsyncSession, job_id: UUID) -> InferenceJob | None:
    result = await session.execute(
        select(InferenceJob)
        .options(selectinload(InferenceJob.results))
        .where(InferenceJob.id == str(job_id))
    )
    return result.scalar_one_or_none()


def build_job_detail(job: InferenceJob) -> JobDetailResponse:
    from ..models.llm import ResultType

    goals = json.loads(job.goals or "[]")
    scenario_ids = json.loads(job.scenario_ids or '["base"]')

    single_field_values = []
    emergent_scenarios = []
    value_summary = None
    project_entry_points = []

    try:
        results = job.results
    except Exception:
        results = []

    for res in results:
        payload = json.loads(res.payload_json)
        if res.result_type == ResultType.single_field:
            single_field_values.append(payload)
        elif res.result_type == ResultType.emergent_scenario:
            emergent_scenarios.append(payload)
        elif res.result_type == ResultType.value_summary:
            value_summary = payload.get("value_summary")
        elif res.result_type == ResultType.project_entry_point:
            project_entry_points = payload.get("project_entry_points", [])

    return JobDetailResponse(
        id=str(job.id),
        name=job.name,
        status=job.status,
        field_count=job.field_count,
        created_at=job.created_at,
        raw_input=job.raw_input,
        goals=goals,
        scenario_ids=scenario_ids,
        error_code=job.error_code,
        error_message=job.error_message,
        single_field_values=single_field_values if single_field_values else None,
        emergent_scenarios=emergent_scenarios if emergent_scenarios else None,
        value_summary=value_summary,
        project_entry_points=project_entry_points if project_entry_points else None,
    )
