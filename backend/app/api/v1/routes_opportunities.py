
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...db.session import get_session
from ...models.alpha import OperationAudit, Review
from ...models.opportunity import OpportunityCard, BusinessObject
from ...models.llm import InferenceResult, ResultType
from ...models.project import Project
from ...models.user import User
from .routes_auth import get_current_user

router = APIRouter(tags=["opportunities"])

@router.get("/projects/{project_id}/opportunities")
async def list_opportunities(
    project_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    stmt = select(OpportunityCard).where(OpportunityCard.project_id == project_id)
    result = await session.execute(stmt)
    cards = result.scalars().all()
    
    response = []
    for c in cards:
        response.append({
            "id": c.id,
            "title": c.title,
            "issue": c.business_issue,
            "action": c.business_action,
            "kpi": c.target_kpi,
            "valueType": ", ".join(c.value_types) if c.value_types else "",
            "status": c.review_status,
            "fields": c.referenced_fields or [],
            "dataGaps": c.data_gaps or []
        })
    return response

@router.post("/projects/{project_id}/opportunities/generate")
async def generate_opportunities(
    project_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    results = (await session.execute(select(InferenceResult).where(InferenceResult.job_id == project_id, InferenceResult.result_type == ResultType.emergent_scenario))).scalars().all()
    if not results:
        raise HTTPException(status_code=409, detail="请先完成数据价值推理")
    cards = []
    for result in results:
        scenario = result.payload_json
        cards.append(OpportunityCard(
            project_id=project_id,
            title=scenario["scenario_name"],
            business_issue=scenario["logic"],
            business_action="依据场景输出形成水利监管优先级和处置任务",
            target_kpi="水功能区风险识别覆盖率、重点监管命中率",
            value_types=["水资源监管", "风险治理"],
            referenced_fields=scenario["fields"],
            data_gaps=scenario.get("data_gaps", []),
            review_status="pending",
            confidence=result.confidence,
        ))
    session.add_all(cards)
    await session.commit()
    return {"status": "success", "generated": len(cards)}

@router.get("/projects/{project_id}/opportunities/{opportunity_id}")
async def get_opportunity(
    project_id: str,
    opportunity_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    stmt = select(OpportunityCard).where(
        OpportunityCard.project_id == project_id,
        OpportunityCard.id == opportunity_id,
    )
    result = await session.execute(stmt)
    card = result.scalars().first()
    if not card:
        raise HTTPException(status_code=404, detail="Opportunity not found")
        
    return {
        "id": card.id,
        "title": card.title,
        "issue": card.business_issue,
        "currentDecision": card.current_decision,
        "action": card.business_action,
        "kpi": card.target_kpi,
        "valueType": ", ".join(card.value_types) if card.value_types else "",
        "status": card.review_status,
        "fields": card.referenced_fields or [],
        "objects": card.referenced_objects or [],
        "dataGaps": card.data_gaps or [],
        "generatedBy": card.generated_by,
        "confidence": card.confidence
    }

@router.post("/projects/{project_id}/opportunities/batch-review")
async def batch_review_opportunities(
    project_id: str,
    payload: dict,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    # payload: { "action": "confirm"|"reject", "ids": [...] }
    ids = payload.get("ids", [])
    if not ids:
        return {"status": "success", "updated_count": 0}
    action = payload.get("action", "confirm")
    if action not in {"confirm", "reject"}:
        raise HTTPException(status_code=400, detail="Invalid review action")
    batch_id = payload.get("batch_id")
    status_map = {"confirm": "confirmed", "reject": "rejected"}
    new_status = status_map.get(action, action)
    
    stmt = select(OpportunityCard).where(
        OpportunityCard.project_id == project_id,
        OpportunityCard.id.in_(ids),
    )
    result = await session.execute(stmt)
    cards = result.scalars().all()
    for c in cards:
        before_json = {"review_status": c.review_status, "title": c.title}
        c.review_status = new_status
        after_json = {"review_status": new_status}
        session.add(
            Review(
                project_id=project_id,
                target_type="opportunity_card",
                target_id=c.id,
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
                target_type="opportunity_card",
                target_id=c.id,
                before_json=before_json,
                after_json=after_json,
            )
        )
        
    await session.commit()
    return {"status": "success", "updated_count": len(cards)}
