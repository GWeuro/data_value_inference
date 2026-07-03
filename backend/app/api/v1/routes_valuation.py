from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...db.session import get_session
from ...models.valuation import DataGap, ValuationVariable

router = APIRouter(tags=["valuation"])

@router.get("/projects/{project_id}/data-gaps")
async def list_data_gaps(project_id: str, session: AsyncSession = Depends(get_session)):
    stmt = select(DataGap).where(DataGap.project_id == project_id)
    result = await session.execute(stmt)
    gaps = result.scalars().all()
    
    if not gaps:
        # Mock initial gaps
        gaps = [
            DataGap(project_id=project_id, need="用户画像特征", importance="必需", status="缺失", suggestion="接入CRM或使用第三方标签补充"),
            DataGap(project_id=project_id, need="环境数据", importance="增强", status="部分可用", suggestion="购买天气API接口历史数据")
        ]
        session.add_all(gaps)
        await session.commit()
        for g in gaps:
            await session.refresh(g)

    return [{"id": g.id, "need": g.need, "importance": g.importance, "status": g.status, "suggestion": g.suggestion} for g in gaps]

@router.get("/projects/{project_id}/valuation-variables")
async def list_valuation_variables(project_id: str, session: AsyncSession = Depends(get_session)):
    stmt = select(ValuationVariable).where(ValuationVariable.project_id == project_id)
    result = await session.execute(stmt)
    vars = result.scalars().all()
    
    if not vars:
        vars = [
            ValuationVariable(project_id=project_id, variable="基准复购率", lower=0.1, upper=0.15, unit="%", source="历史报表"),
            ValuationVariable(project_id=project_id, variable="提升幅度(DELTA_P)", lower=0.01, upper=0.03, unit="%", source="行业基准"),
            ValuationVariable(project_id=project_id, variable="客单价(AOV)", lower=150, upper=200, unit="CNY", source="历史报表")
        ]
        session.add_all(vars)
        await session.commit()
        for v in vars:
            await session.refresh(v)

    return [{"id": v.id, "variable": v.variable, "lower": v.lower, "upper": v.upper, "unit": v.unit, "source": v.source} for v in vars]
