import json
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.job import InferenceJob, JobStatus
from ..schemas.job import CreateJobRequest, JobDetailResponse, JobListResponse, JobSummary


async def create_job(session: AsyncSession, payload: CreateJobRequest) -> InferenceJob:
    job = InferenceJob(
        name=payload.name,
        input_type=payload.input_type,
        raw_input=payload.raw_input,
        goals=json.dumps(payload.goals, ensure_ascii=False),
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
    result = await session.execute(select(InferenceJob).where(InferenceJob.id == str(job_id)))
    return result.scalar_one_or_none()


def build_job_detail(job: InferenceJob) -> JobDetailResponse:
    goals = json.loads(job.goals or "[]")
    return JobDetailResponse(
        id=str(job.id),
        name=job.name,
        status=job.status,
        field_count=job.field_count,
        created_at=job.created_at,
        raw_input=job.raw_input,
        goals=goals,
        error_code=job.error_code,
        error_message=job.error_message,
    )
