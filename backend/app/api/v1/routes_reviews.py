from fastapi import APIRouter
from ...schemas.review import CreateReviewRequest, CreateReviewResponse

router = APIRouter(tags=["reviews"])


@router.post("/reviews", response_model=CreateReviewResponse)
async def create_review(payload: CreateReviewRequest):
    # TODO: 接入 KnowledgeService，当前先返回占位结果
    return CreateReviewResponse(status="ok", knowledge_updated=False)
