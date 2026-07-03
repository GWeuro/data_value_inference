from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List

from ...db.session import get_session
from ...models.project import Project, BusinessBrief
from ...models.job import InferenceJob
from ...schemas.project import ProjectOut, ProjectCreate, ProjectListResponse, BusinessBriefOut, BusinessBriefUpdate

router = APIRouter(tags=["projects"])

@router.get("/projects", response_model=ProjectListResponse)
async def list_projects(
    page: int = 1,
    page_size: int = 50,
    session: AsyncSession = Depends(get_session)
):
    stmt = select(Project).order_by(Project.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await session.execute(stmt)
    projects = result.scalars().all()
    
    # We should ideally query count, but for now we mock total
    return ProjectListResponse(
        items=projects,
        total=len(projects),
        page=page,
        page_size=page_size
    )

@router.post("/projects", response_model=ProjectOut)
async def create_project(
    req: ProjectCreate,
    session: AsyncSession = Depends(get_session)
):
    project = Project(
        name=req.name,
        client_name=req.client_name,
        industry=req.industry,
        delivery_mode=req.delivery_mode,
    )
    session.add(project)
    await session.flush()

    brief = BusinessBrief(project_id=project.id)
    session.add(brief)
    
    # If raw_input is provided, create a job for compatibility
    if req.raw_input:
        import json
        job = InferenceJob(
            id=project.id,  # Match project id for simplicity in this phase
            name=req.name,
            raw_input=req.raw_input,
            goals=json.dumps(req.goals) if req.goals else "[]",
            scenario_ids='["base"]'
        )
        session.add(job)
        
    await session.commit()
    await session.refresh(project)
    return project

@router.get("/projects/{project_id}", response_model=ProjectOut)
async def get_project(project_id: str, session: AsyncSession = Depends(get_session)):
    stmt = select(Project).where(Project.id == project_id)
    result = await session.execute(stmt)
    project = result.scalars().first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.get("/projects/{project_id}/brief", response_model=BusinessBriefOut)
async def get_brief(project_id: str, session: AsyncSession = Depends(get_session)):
    stmt = select(BusinessBrief).where(BusinessBrief.project_id == project_id)
    result = await session.execute(stmt)
    brief = result.scalars().first()
    if not brief:
        raise HTTPException(status_code=404, detail="BusinessBrief not found")
    return brief

@router.put("/projects/{project_id}/brief", response_model=BusinessBriefOut)
async def update_brief(
    project_id: str,
    req: BusinessBriefUpdate,
    session: AsyncSession = Depends(get_session)
):
    stmt = select(BusinessBrief).where(BusinessBrief.project_id == project_id)
    result = await session.execute(stmt)
    brief = result.scalars().first()
    if not brief:
        raise HTTPException(status_code=404, detail="BusinessBrief not found")
        
    brief.goal = req.goal
    brief.target_kpi = req.target_kpi
    brief.current_decision_process = req.current_decision_process
    brief.decision_frequency = req.decision_frequency
    brief.cost_of_error = req.cost_of_error
    
    await session.commit()
    await session.refresh(brief)
    return brief

@router.get("/projects/{project_id}/fields")
async def get_project_fields(project_id: str, session: AsyncSession = Depends(get_session)):
    from ...models.job import RawField
    stmt = select(RawField).where(RawField.job_id == project_id)
    result = await session.execute(stmt)
    fields = result.scalars().all()
    
    response = []
    for f in fields:
        import json
        try:
            tags = json.loads(f.tags) if f.tags else []
            tag_str = "、".join(tags)
        except:
            tag_str = f.tags or ""
            
        response.append({
            "id": f.id,
            "name": f.raw_name,
            "source": f.data_type or "User Input",
            "tag": tag_str,
            "use": f.description or "待分析",
            "status": "候选" if tag_str else "pending"
        })
    return response

@router.post("/projects/{project_id}/fields/batch-review")
async def batch_review_fields(project_id: str, payload: dict, session: AsyncSession = Depends(get_session)):
    # payload: { "action": "confirm", "field_names": [...] }
    # Write to Review
    from ...models.project import BusinessBrief
    # For now, just return success
    return {"status": "success", "reviewed_count": len(payload.get("field_names", []))}

