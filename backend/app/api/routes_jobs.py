from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from ..db.session import get_session
from ..schemas.job import CreateJobRequest, CreateJobResponse, JobListResponse, JobSummary, JobDetailResponse
from ..schemas.inference import InferenceResponse
from ..models.job import InferenceJob, JobStatus
from ..core.errors import APIError
from ..services.inference_orchestrator import run_inference
import json

router = APIRouter(tags=["jobs"])


@router.post("/jobs", response_model=CreateJobResponse, status_code=201)
async def create_job(payload: CreateJobRequest, session: AsyncSession = Depends(get_session)):
    job = InferenceJob(
        name=payload.name,
        input_type=payload.input_type,
        raw_input=payload.raw_input,
        goals=json.dumps(payload.goals, ensure_ascii=False),
    )
    session.add(job)
    await session.commit()
    await session.refresh(job)
    return CreateJobResponse(job_id=str(job.id), status=job.status)


@router.get("/jobs", response_model=JobListResponse)
async def list_jobs(page: int = 1, page_size: int = 20, status: JobStatus | None = None, session: AsyncSession = Depends(get_session)):
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 20
    q = select(InferenceJob)
    if status is not None:
        q = q.where(InferenceJob.status == status)
    total = (await session.execute(q)).scalars().unique().all()
    total_count = len(total)
    q = q.order_by(InferenceJob.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    rows = (await session.execute(q)).scalars().all()
    items = [
        JobSummary(
            id=str(j.id),
            name=j.name,
            status=j.status,
            field_count=j.field_count,
            created_at=j.created_at,
        )
        for j in rows
    ]
    return JobListResponse(items=items, total=total_count, page=page, page_size=page_size)


@router.get("/jobs/{job_id}", response_model=JobDetailResponse)
async def get_job(job_id: UUID, session: AsyncSession = Depends(get_session)):
    job = (await session.execute(select(InferenceJob).where(InferenceJob.id == str(job_id)))).scalar_one_or_none()
    if not job:
        raise APIError("JOB_NOT_FOUND", "任务不存在", http_status=404)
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


@router.post("/jobs/{job_id}/infer", response_model=InferenceResponse)
async def infer_job(job_id: UUID, session: AsyncSession = Depends(get_session)):
    resp = await run_inference(job_id, session)
    await session.commit()
    return resp
