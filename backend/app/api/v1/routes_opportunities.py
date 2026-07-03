import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...db.session import get_session
from ...models.opportunity import OpportunityCard, BusinessObject
from ...models.project import Project

router = APIRouter(tags=["opportunities"])

@router.get("/projects/{project_id}/opportunities")
async def list_opportunities(project_id: str, session: AsyncSession = Depends(get_session)):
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
            "valueType": ", ".join(json.loads(c.value_types)) if c.value_types else "",
            "status": c.review_status,
            "fields": json.loads(c.referenced_fields) if c.referenced_fields else [],
            "dataGaps": json.loads(c.data_gaps) if c.data_gaps else []
        })
    return response

@router.post("/projects/{project_id}/opportunities/generate")
async def generate_opportunities(project_id: str, session: AsyncSession = Depends(get_session)):
    # Mock generation for Phase 5 testing
    card = OpportunityCard(
        project_id=project_id,
        title="基于用户行为的复购预测",
        business_issue="无法准确预测用户复购意向，营销资源投放粗放",
        business_action="针对高复购概率用户减少补贴，针对中等概率用户定向发放券",
        target_kpi="复购率、营销ROI",
        value_types=json.dumps(["营销优化", "收入增长"]),
        referenced_fields=json.dumps(["user_id", "order_time", "order_amount"]),
        review_status="pending",
        confidence=0.88
    )
    session.add(card)
    await session.commit()
    await session.refresh(card)
    return {"status": "success", "generated": 1}

@router.get("/projects/{project_id}/opportunities/{opportunity_id}")
async def get_opportunity(project_id: str, opportunity_id: str, session: AsyncSession = Depends(get_session)):
    stmt = select(OpportunityCard).where(OpportunityCard.id == opportunity_id)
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
        "valueType": ", ".join(json.loads(card.value_types)) if card.value_types else "",
        "status": card.review_status,
        "fields": json.loads(card.referenced_fields) if card.referenced_fields else [],
        "objects": json.loads(card.referenced_objects) if card.referenced_objects else [],
        "dataGaps": json.loads(card.data_gaps) if card.data_gaps else [],
        "generatedBy": card.generated_by,
        "confidence": card.confidence
    }

@router.post("/projects/{project_id}/opportunities/batch-review")
async def batch_review_opportunities(project_id: str, payload: dict, session: AsyncSession = Depends(get_session)):
    # payload: { "action": "confirm"|"reject", "ids": [...] }
    ids = payload.get("ids", [])
    action = payload.get("action", "confirm")
    new_status = "confirmed" if action == "confirm" else "rejected"
    
    stmt = select(OpportunityCard).where(OpportunityCard.id.in_(ids))
    result = await session.execute(stmt)
    cards = result.scalars().all()
    for c in cards:
        c.review_status = new_status
        
    await session.commit()
    return {"status": "success", "updated_count": len(cards)}
