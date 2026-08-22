from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from ...schemas.review import CreateReviewRequest, CreateReviewResponse
from .routes_auth import get_current_user
from ...db.session import get_session
from ...models.alpha import (
    AssetDisposition,
    CausalHypothesis,
    DataField,
    FieldRequirement,
    FieldTagSuggestion,
    OperationAudit,
    Review,
    ValueEstimate,
)
from ...models.opportunity import BusinessObject, OpportunityCard
from ...models.project import BusinessBrief
from ...models.report import Report
from ...models.user import User

router = APIRouter(tags=["reviews"])


TARGET_MODELS = {
    "business_brief": BusinessBrief,
    "data_field": DataField,
    "field_tag_suggestion": FieldTagSuggestion,
    "business_object": BusinessObject,
    "opportunity_card": OpportunityCard,
    "field_requirement": FieldRequirement,
    "causal_hypothesis": CausalHypothesis,
    "value_estimate": ValueEstimate,
    "report": Report,
    "asset_disposition": AssetDisposition,
}

ACTION_STATUS = {
    "confirm": "confirmed",
    "edit": "pending",
    "reject": "rejected",
    "merge": "merged",
    "split": "split",
    "rollback": "rolled_back",
    "request_more_info": "needs_more_info",
    "mark_as_template": "template_candidate",
}


@router.post("/reviews", response_model=CreateReviewResponse)
async def create_review(
    payload: CreateReviewRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    model = TARGET_MODELS[payload.target_type]
    target = await session.get(model, payload.target_id)
    if target is None:
        raise HTTPException(status_code=404, detail="Review target not found")
    if getattr(target, "project_id", payload.project_id) != payload.project_id:
        raise HTTPException(status_code=404, detail="Review target not found")

    before_json = payload.before_json or {
        "review_status": getattr(target, "review_status", None)
    }
    target_status = ACTION_STATUS[payload.action]
    if payload.action == "edit":
        for key, value in payload.after_json.items():
            if key in {"id", "project_id", "created_at", "updated_at"}:
                continue
            if hasattr(target, key):
                setattr(target, key, value)
        if hasattr(target, "version_no") and target.version_no is not None:
            target.version_no += 1
        if hasattr(target, "needs_revalidation"):
            target.needs_revalidation = True
    if hasattr(target, "review_status"):
        target.review_status = target_status

    review = Review(
        project_id=payload.project_id,
        target_type=payload.target_type,
        target_id=payload.target_id,
        target_version_id=payload.target_version_id,
        action=payload.action,
        before_json=before_json,
        after_json=payload.after_json,
        comment=payload.comment,
        reviewer_role=payload.reviewer_role,
        review_source=payload.review_source,
        batch_id=payload.batch_id,
        created_by=current_user.username,
    )
    session.add(review)
    session.add(
        OperationAudit(
            project_id=payload.project_id,
            actor=current_user.username,
            action=f"review.{payload.action}",
            target_type=payload.target_type,
            target_id=payload.target_id,
            before_json=before_json,
            after_json={"review_status": target_status, **payload.after_json},
        )
    )
    await session.commit()
    await session.refresh(review)

    return CreateReviewResponse(
        status="ok",
        knowledge_updated=True,
        review_id=review.id,
        target_status=getattr(target, "review_status", None),
    )
