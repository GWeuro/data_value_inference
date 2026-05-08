from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from ...db.session import get_session
from ...schemas.job import CreateJobRequest, CreateJobResponse, JobListResponse, JobDetailResponse
from ...schemas.inference import InferenceResponse
from ...models.job import JobStatus
from ...core.errors import APIError
from ...repositories.jobs import (
    build_job_detail,
    create_job as create_job_record,
    get_job_by_id,
    list_jobs as list_job_records,
)
from ...workflows.inference_workflow import run_inference

router = APIRouter(tags=["jobs"])


@router.post("/jobs", response_model=CreateJobResponse, status_code=201)
async def create_job(payload: CreateJobRequest, session: AsyncSession = Depends(get_session)):
    job = await create_job_record(session, payload)
    await session.commit()
    return CreateJobResponse(job_id=str(job.id), status=job.status)


@router.get("/jobs", response_model=JobListResponse)
async def list_jobs(page: int = 1, page_size: int = 20, status: JobStatus | None = None, session: AsyncSession = Depends(get_session)):
    return await list_job_records(session, page=page, page_size=page_size, status=status)


@router.get("/jobs/{job_id}", response_model=JobDetailResponse)
async def get_job(job_id: UUID, session: AsyncSession = Depends(get_session)):
    job = await get_job_by_id(session, job_id)
    if not job:
        raise APIError("JOB_NOT_FOUND", "任务不存在", http_status=404)
    return build_job_detail(job)


@router.post("/jobs/{job_id}/infer", response_model=InferenceResponse)
async def infer_job(job_id: UUID, session: AsyncSession = Depends(get_session)):
    resp = await run_inference(job_id, session)
    await session.commit()
    return resp
