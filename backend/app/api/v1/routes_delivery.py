from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...db.session import get_session
from ...models.alpha import AssetDisposition, SimulationRun
from ...models.opportunity import OpportunityCard
from ...models.report import Report
from ...models.user import User
from .routes_auth import get_current_user

router = APIRouter(tags=["delivery"])


@router.get("/projects/{project_id}/simulation-runs")
async def list_simulation_runs(project_id: str, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    runs = (await session.execute(select(SimulationRun).where(SimulationRun.project_id == project_id))).scalars().all()
    return [{"id": run.id, "status": run.status, "method_note": run.method_note, "output": run.output_json} for run in runs]


@router.post("/projects/{project_id}/simulation-runs")
async def create_simulation_run(project_id: str, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    opportunity = (await session.execute(select(OpportunityCard).where(OpportunityCard.project_id == project_id, OpportunityCard.review_status == "confirmed"))).scalars().first()
    if opportunity is None:
        raise HTTPException(status_code=409, detail="请先确认至少一张机会卡片")
    run = SimulationRun(
        project_id=project_id,
        opportunity_id=opportunity.id,
        input_json={"opportunity_id": opportunity.id, "assumption": "按监控级别和排污能力进行规则分级"},
        output_json={"scenario": opportunity.title, "result": "形成重点监管优先级候选", "disclaimer": "规则型情景模拟，不声明统计因果。"},
    )
    session.add(run)
    await session.commit()
    await session.refresh(run)
    return {"id": run.id, "status": run.status, "output": run.output_json}


@router.get("/projects/{project_id}/asset-dispositions")
async def list_asset_dispositions(project_id: str, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    items = (await session.execute(select(AssetDisposition).where(AssetDisposition.project_id == project_id))).scalars().all()
    return [{"id": item.id, "asset_type": item.asset_type, "disposition": item.disposition, "approval_status": item.approval_status} for item in items]


@router.post("/projects/{project_id}/asset-dispositions")
async def create_asset_disposition(project_id: str, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    report = (await session.execute(select(Report).where(Report.project_id == project_id).order_by(Report.created_at.desc()))).scalars().first()
    if report is None:
        raise HTTPException(status_code=409, detail="请先生成报告")
    item = AssetDisposition(project_id=project_id, source_object_type="report", source_object_id=report.id, asset_type="water-regulation-rule", disposition="published", approval_status="approved", approved_by=current_user.username)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return {"id": item.id, "asset_type": item.asset_type, "disposition": item.disposition, "approval_status": item.approval_status}
