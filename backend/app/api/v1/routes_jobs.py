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
from ...services.scenario_loader import load_scenario_context
from .routes_auth import get_current_user
from ...models.user import User

router = APIRouter(tags=["jobs"])


@router.post("/jobs", response_model=CreateJobResponse, status_code=201)
async def create_job(
    payload: CreateJobRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    load_scenario_context(payload.scenario_ids)
    job = await create_job_record(session, payload)
    await session.commit()
    return CreateJobResponse(job_id=str(job.id), status=job.status)


@router.get("/jobs", response_model=JobListResponse)
async def list_jobs(
    page: int = 1,
    page_size: int = 20,
    status: JobStatus | None = None,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    return await list_job_records(session, page=page, page_size=page_size, status=status)


@router.get("/jobs/{job_id}", response_model=JobDetailResponse)
async def get_job(
    job_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    job = await get_job_by_id(session, job_id)
    if not job:
        raise APIError("JOB_NOT_FOUND", "任务不存在", http_status=404)
    return build_job_detail(job)


@router.post("/jobs/{job_id}/infer", response_model=InferenceResponse)
async def infer_job(
    job_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    try:
        resp = await run_inference(job_id, session)
    except APIError:
        await session.commit()
        raise
    else:
        await session.commit()
        return resp


@router.delete("/jobs/{job_id}", status_code=204)
async def delete_job(
    job_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    job = await get_job_by_id(session, job_id)
    if not job:
        raise APIError("JOB_NOT_FOUND", "任务不存在", http_status=404)
    await session.delete(job)
    await session.commit()
    return
