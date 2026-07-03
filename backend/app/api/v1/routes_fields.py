import json
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from app.db.session import get_session
from app.models.job import RawField
from app.services.scenario_loader import load_scenario_context
from app.core.errors import APIError

router = APIRouter(tags=["Fields"])

@router.get("/fields/search_by_scenario")
async def search_fields_by_scenario(
    scenario_id: str = Query(..., description="Scenario ID to search for"),
    session: AsyncSession = Depends(get_session)
):
    try:
        scenario_context = load_scenario_context([scenario_id])
    except APIError as e:
        raise e

    # Extract all relevant tags for this scenario
    relevant_tags = set()
    for rule in scenario_context.tag_rules:
        relevant_tags.add(rule.tag)
    for crule in scenario_context.combination_rules:
        relevant_tags.update(crule.required_tags)
        relevant_tags.update(crule.optional_tags)
    
    if not relevant_tags:
        return {
            "scenario_id": scenario_id,
            "matched_tags": [],
            "fields": []
        }

    # Build OR condition for each tag
    conditions = []
    for tag in relevant_tags:
        conditions.append(RawField.tags.like(f'%"{tag}"%'))
    
    stmt = select(RawField).where(or_(*conditions))
    result = await session.execute(stmt)
    fields = result.scalars().all()

    response_fields = []
    for f in fields:
        try:
            tags_list = json.loads(f.tags) if f.tags else []
        except:
            tags_list = []
        response_fields.append({
            "job_id": f.job_id,
            "raw_name": f.raw_name,
            "tags": tags_list,
            "tag_evidence": f.tag_evidence
        })

    return {
        "scenario_id": scenario_id,
        "matched_tags": list(relevant_tags),
        "fields": response_fields
    }
