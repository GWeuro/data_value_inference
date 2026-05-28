from fastapi import APIRouter, Depends
from ...schemas.review import CreateReviewRequest, CreateReviewResponse
from .routes_auth import get_current_user
from ...models.user import User

router = APIRouter(tags=["reviews"])


@router.post("/reviews", response_model=CreateReviewResponse)
async def create_review(
    payload: CreateReviewRequest,
    current_user: User = Depends(get_current_user),
):
    # TODO: 接入 KnowledgeService，当前先返回占位结果
    return CreateReviewResponse(status="ok", knowledge_updated=False)

