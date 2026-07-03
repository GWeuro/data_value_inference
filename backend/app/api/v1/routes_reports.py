from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...db.session import get_session
from ...models.report import Report
from ...models.project import Project

router = APIRouter(tags=["reports"])

@router.get("/projects/{project_id}/reports")
async def list_reports(project_id: str, session: AsyncSession = Depends(get_session)):
    stmt = select(Report).where(Report.project_id == project_id)
    result = await session.execute(stmt)
    reports = result.scalars().all()
    return [{"id": r.id, "title": r.title, "content": r.content, "status": r.status, "createdAt": r.created_at} for r in reports]

@router.post("/projects/{project_id}/reports/generate")
async def generate_report(project_id: str, session: AsyncSession = Depends(get_session)):
    stmt = select(Project).where(Project.id == project_id)
    result = await session.execute(stmt)
    project = result.scalars().first()
    
    report_title = f"{project.name if project else '未知项目'} 诊断摘要"
    report_content = "价值区间：8,000 - 94,500 CNY/年，非收益承诺。\n包含 1 个已确认机会。\n系统已生成初步模拟结果。"
    
    report = Report(project_id=project_id, title=report_title, content=report_content, status="published")
    session.add(report)
    await session.commit()
    await session.refresh(report)
    
    return {"id": report.id, "title": report.title, "content": report.content, "status": report.status}
