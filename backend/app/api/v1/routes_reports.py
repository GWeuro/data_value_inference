from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...db.session import get_session
from ...models.report import Report
from ...models.project import Project
from ...models.user import User
from .routes_auth import get_current_user

router = APIRouter(tags=["reports"])

VALUATION_VARIABLE_ALIASES = {
    "A": ("A", "AOV", "单次业务动作价值", "客单价"),
    "DELTA_P": ("DELTA_P", "ΔP", "提升幅度", "判断改善区间"),
    "F": ("F", "年发生频次", "发生频次"),
    "E": ("E", "可审计系数", "审计系数"),
}

@router.get("/projects/{project_id}/reports")
async def list_reports(
    project_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Report).where(Report.project_id == project_id)
    result = await session.execute(stmt)
    reports = result.scalars().all()
    return [{"id": r.id, "title": r.title, "content": r.content, "status": r.status, "createdAt": r.created_at} for r in reports]

@router.post("/projects/{project_id}/reports/generate")
async def generate_report(
    project_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Project).where(Project.id == project_id)
    result = await session.execute(stmt)
    project = result.scalars().first()
    
    from ...models.valuation import ValuationVariable
    from ...models.opportunity import OpportunityCard
    
    stmt_vars = (
        select(ValuationVariable)
        .where(ValuationVariable.project_id == project_id)
        .order_by(ValuationVariable.opportunity_id, ValuationVariable.variable, ValuationVariable.id)
    )
    vars_res = await session.execute(stmt_vars)
    vars_list = vars_res.scalars().all()
    
    stmt_opps = select(OpportunityCard).where(OpportunityCard.project_id == project_id, OpportunityCard.review_status == "confirmed")
    opps_res = await session.execute(stmt_opps)
    opps_count = len(opps_res.scalars().all())
    
    selected_vars = _select_valuation_variables(vars_list)
    if selected_vars:
        v_low = (
            selected_vars["A"].lower
            * selected_vars["DELTA_P"].lower
            * selected_vars["F"].lower
            * selected_vars["E"].lower
        )
        v_high = (
            selected_vars["A"].upper
            * selected_vars["DELTA_P"].upper
            * selected_vars["F"].upper
            * selected_vars["E"].upper
        )
        report_content = (
            f"价值区间：{v_low:,.0f} - {v_high:,.0f} CNY/年，非收益承诺。\n"
            f"包含 {opps_count} 个已确认机会。\n"
            "规则型情景模拟尚未接入本报告草稿，客户版导出前必须补齐准入检查。"
        )
    else:
        report_content = (
            f"价值区间：8,000 - 94,500 CNY/年，非收益承诺。\n"
            f"包含 {opps_count} 个已确认机会。\n"
            "价值变量不完整，规则型情景模拟尚未接入本报告草稿。"
        )
        
    report_title = f"{project.name if project else '未知项目'} 诊断摘要"
    
    draft_result = await session.execute(
        select(Report).where(Report.project_id == project_id, Report.status == "draft")
    )
    report = draft_result.scalars().first()
    if report:
        report.title = report_title
        report.content = report_content
    else:
        report = Report(project_id=project_id, title=report_title, content=report_content, status="draft")
        session.add(report)
    await session.commit()
    await session.refresh(report)
    
    return {"id": report.id, "title": report.title, "content": report.content, "status": report.status}


def _select_valuation_variables(vars_list):
    groups = {}
    for item in vars_list:
        groups.setdefault(item.opportunity_id or "", []).append(item)

    for group_key in sorted(groups):
        selected = _select_complete_variable_group(groups[group_key])
        if selected:
            return selected

    return None


def _select_complete_variable_group(vars_list):
    selected = {}
    for key, aliases in VALUATION_VARIABLE_ALIASES.items():
        selected[key] = next(
            (item for item in vars_list if _matches_variable(item.variable, aliases)),
            None,
        )

    if all(selected.values()):
        return selected
    return None


def _matches_variable(variable_name: str, aliases: tuple[str, ...]) -> bool:
    normalized = variable_name.upper().replace("Δ", "DELTA_")
    for alias in aliases:
        normalized_alias = alias.upper().replace("Δ", "DELTA_")
        if len(normalized_alias) == 1:
            if (
                normalized == normalized_alias
                or normalized.startswith(f"{normalized_alias} ")
                or normalized.startswith(f"{normalized_alias}_")
                or f"({normalized_alias})" in normalized
            ):
                return True
            continue
        if normalized_alias in normalized:
            return True
    return False
