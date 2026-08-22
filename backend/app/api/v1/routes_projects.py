from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from sqlalchemy.orm import selectinload
from typing import List

from ...db.session import get_session
from ...models.project import Project, BusinessBrief
from ...models.job import InferenceJob, RawField
from ...models.alpha import OperationAudit, Review
from ...models.opportunity import OpportunityCard
from ...models.alpha import AssetDisposition, SimulationRun
from ...models.report import Report
from ...schemas.project import ProjectOut, ProjectCreate, ProjectListResponse, BusinessBriefOut, BusinessBriefUpdate
from .routes_auth import get_current_user
from ...models.user import User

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
        job = InferenceJob(
            id=project.id,  # Match project id for simplicity in this phase
            name=req.name,
            raw_input=req.raw_input,
            goals=req.goals or [],
            scenario_ids=["base"]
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
        tags = f.tags or []
        if isinstance(tags, list):
            tag_str = "、".join(tags)
        else:
            tag_str = str(tags)
            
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
async def batch_review_fields(
    project_id: str,
    payload: dict,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    # payload: { "action": "confirm", "field_names": [...] }
    field_names = payload.get("field_names", [])
    action = payload.get("action", "confirm")
    batch_id = payload.get("batch_id")
    status_map = {"confirm": "confirmed", "reject": "rejected", "edit": "edited"}
    target_status = status_map.get(action, action)

    stmt = select(RawField).where(
        RawField.job_id == project_id,
        RawField.raw_name.in_(field_names),
    )
    result = await session.execute(stmt)
    fields = result.scalars().all()

    for field in fields:
        before_json = {"raw_name": field.raw_name, "tags": field.tags}
        after_json = {"review_status": target_status}
        session.add(
            Review(
                project_id=project_id,
                target_type="data_field",
                target_id=field.id,
                action=action,
                before_json=before_json,
                after_json=after_json,
                comment=payload.get("comment", ""),
                reviewer_role=payload.get("reviewer_role", ""),
                review_source="human",
                batch_id=batch_id,
                created_by=current_user.username,
            )
        )
        session.add(
            OperationAudit(
                project_id=project_id,
                actor=current_user.username,
                action=f"review.{action}",
                target_type="data_field",
                target_id=field.id,
                before_json=before_json,
                after_json=after_json,
            )
        )

    await session.commit()
    return {"status": "success", "reviewed_count": len(fields)}


@router.get("/projects/{project_id}/gates")
async def get_gate_status(project_id: str, session: AsyncSession = Depends(get_session)):
    project = await session.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    brief_result = await session.execute(
        select(BusinessBrief).where(BusinessBrief.project_id == project_id)
    )
    brief = brief_result.scalars().first()

    confirmed_cards_result = await session.execute(
        select(func.count())
        .select_from(OpportunityCard)
        .where(
            OpportunityCard.project_id == project_id,
            OpportunityCard.review_status == "confirmed",
        )
    )
    confirmed_cards = confirmed_cards_result.scalar_one()

    gates = []
    gate_01_blockers = []
    if not brief or brief.review_status != "confirmed":
        gate_01_blockers.append(
            {
                "code": "BRIEF_NOT_CONFIRMED",
                "message": "业务简报尚未确认",
                "recovery": f"/projects/{project_id}/brief",
            }
        )
    gates.append(
        {
            "code": "GATE-01",
            "name": "字段与标签基线",
            "passed": not gate_01_blockers,
            "blockers": gate_01_blockers,
        }
    )

    delivery_mode = getattr(project.delivery_mode, "value", project.delivery_mode)
    min_cards = 1 if delivery_mode == "demo" else 3
    max_cards = None if delivery_mode == "demo" else 5
    gate_02_blockers = []
    if confirmed_cards < min_cards or (max_cards is not None and confirmed_cards > max_cards):
        gate_02_blockers.append(
            {
                "code": "CARD_COUNT_OUT_OF_RANGE",
                "message": (
                    "demo 模式至少确认 1 张机会卡片"
                    if delivery_mode == "demo"
                    else "standard 模式必须确认 3-5 张机会卡片"
                ),
                "recovery": f"/projects/{project_id}/opportunities",
            }
        )
    gates.append(
        {
            "code": "GATE-02",
            "name": "机会卡片基线",
            "passed": not gate_02_blockers,
            "blockers": gate_02_blockers,
        }
    )

    simulation = (await session.execute(select(func.count()).select_from(SimulationRun).where(SimulationRun.project_id == project_id, SimulationRun.status == "succeeded"))).scalar_one()
    gate_03_blockers = [] if simulation else [{"code": "SIMULATION_REQUIRED", "message": "请完成至少一次规则型情景模拟", "recovery": f"/projects/{project_id}/simulation"}]
    gates.append({"code": "GATE-03", "name": "价值与验证基线", "passed": not gate_03_blockers, "blockers": gate_03_blockers})

    report = (await session.execute(select(func.count()).select_from(Report).where(Report.project_id == project_id))).scalar_one()
    asset = (await session.execute(select(func.count()).select_from(AssetDisposition).where(AssetDisposition.project_id == project_id, AssetDisposition.approval_status == "approved"))).scalar_one()
    gate_04_blockers = []
    if not report:
        gate_04_blockers.append({"code": "REPORT_REQUIRED", "message": "请先生成报告", "recovery": f"/projects/{project_id}/report"})
    if not asset:
        gate_04_blockers.append({"code": "ASSET_REQUIRED", "message": "请完成资产回写", "recovery": f"/projects/{project_id}/assets"})
    gates.append({"code": "GATE-04", "name": "报告与资产基线", "passed": not gate_04_blockers, "blockers": gate_04_blockers})

    return {"project_id": project_id, "delivery_mode": delivery_mode, "gates": gates}
