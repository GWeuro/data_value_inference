import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.security import create_access_token, hash_password
from app.db.session import Base, get_session
from app.main import app
from app.models.alpha import OperationAudit, Review
from app.models.job import RawField
from app.models.opportunity import OpportunityCard
from app.models.project import Project
from app.models.user import User


@pytest_asyncio.fixture()
async def review_client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async def override_get_session():
        async with async_session() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    async with async_session() as session:
        user = User(
            username="reviewer",
            hashed_password=hash_password("pw"),
            is_active=True,
        )
        session.add(user)
        session.add(
            Project(
                id="project-review",
                name="Review 项目",
                delivery_mode="standard",
            )
        )
        session.add(
            OpportunityCard(
                id="card-1",
                project_id="project-review",
                title="机会卡片",
                business_issue="issue",
                review_status="pending",
            )
        )
        session.add(
            Project(
                id="project-other",
                name="Other 项目",
                delivery_mode="standard",
            )
        )
        session.add(
            OpportunityCard(
                id="card-other",
                project_id="project-other",
                title="其他项目卡片",
                business_issue="issue",
                review_status="pending",
            )
        )
        session.add(
            RawField(
                id="field-1",
                job_id="project-review",
                raw_name="客户编号",
                normalized_name="客户编号",
            )
        )
        await session.commit()

    token = create_access_token({"sub": "reviewer"})
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client, async_session, {"Authorization": f"Bearer {token}"}

    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_post_reviews_persists_review_and_updates_target(review_client):
    client, async_session, headers = review_client

    response = await client.post(
        "/api/v1/reviews",
        headers=headers,
        json={
            "project_id": "project-review",
            "target_type": "opportunity_card",
            "target_id": "card-1",
            "action": "confirm",
            "after_json": {"review_status": "confirmed"},
            "comment": "确认进入报告候选",
            "reviewer_role": "product",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["target_status"] == "confirmed"

    async with async_session() as session:
        card = await session.get(OpportunityCard, "card-1")
        assert card.review_status == "confirmed"

        reviews = (await session.execute(select(Review))).scalars().all()
        assert len(reviews) == 1
        assert reviews[0].target_type == "opportunity_card"
        assert reviews[0].action == "confirm"

        audits = (await session.execute(select(OperationAudit))).scalars().all()
        assert len(audits) == 1
        assert audits[0].action == "review.confirm"


@pytest.mark.asyncio
async def test_post_reviews_unknown_target_returns_404(review_client):
    client, _, headers = review_client

    response = await client.post(
        "/api/v1/reviews",
        headers=headers,
        json={
            "project_id": "project-review",
            "target_type": "opportunity_card",
            "target_id": "missing",
            "action": "confirm",
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_post_reviews_without_token_returns_401(review_client):
    client, _, _ = review_client

    response = await client.post(
        "/api/v1/reviews",
        json={
            "project_id": "project-review",
            "target_type": "opportunity_card",
            "target_id": "card-1",
            "action": "confirm",
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_post_reviews_rejects_cross_project_target(review_client):
    client, _, headers = review_client

    response = await client.post(
        "/api/v1/reviews",
        headers=headers,
        json={
            "project_id": "project-review",
            "target_type": "opportunity_card",
            "target_id": "card-other",
            "action": "confirm",
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_batch_review_fields_writes_individual_reviews(review_client):
    client, async_session, headers = review_client

    response = await client.post(
        "/api/v1/projects/project-review/fields/batch-review",
        headers=headers,
        json={
            "action": "confirm",
            "field_names": ["客户编号"],
            "batch_id": "batch-1",
        },
    )

    assert response.status_code == 200
    assert response.json()["reviewed_count"] == 1

    async with async_session() as session:
        reviews = (await session.execute(select(Review))).scalars().all()
        assert len(reviews) == 1
        assert reviews[0].target_type == "data_field"
        assert reviews[0].batch_id == "batch-1"


@pytest.mark.asyncio
async def test_batch_review_opportunities_writes_individual_reviews(review_client):
    client, async_session, headers = review_client

    response = await client.post(
        "/api/v1/projects/project-review/opportunities/batch-review",
        headers=headers,
        json={
            "action": "confirm",
            "ids": ["card-1"],
            "batch_id": "opp-batch-1",
            "comment": "确认进入机会卡片基线",
        },
    )

    assert response.status_code == 200
    assert response.json()["updated_count"] == 1

    async with async_session() as session:
        card = await session.get(OpportunityCard, "card-1")
        assert card.review_status == "confirmed"

        reviews = (await session.execute(select(Review))).scalars().all()
        assert len(reviews) == 1
        assert reviews[0].target_type == "opportunity_card"
        assert reviews[0].batch_id == "opp-batch-1"

        audits = (await session.execute(select(OperationAudit))).scalars().all()
        assert len(audits) == 1
        assert audits[0].action == "review.confirm"


@pytest.mark.asyncio
async def test_batch_review_opportunities_ignores_cross_project_ids(review_client):
    client, async_session, headers = review_client

    response = await client.post(
        "/api/v1/projects/project-review/opportunities/batch-review",
        headers=headers,
        json={
            "action": "confirm",
            "ids": ["card-other"],
            "batch_id": "opp-batch-cross-project",
        },
    )

    assert response.status_code == 200
    assert response.json()["updated_count"] == 0

    async with async_session() as session:
        other_card = await session.get(OpportunityCard, "card-other")
        assert other_card.review_status == "pending"

        reviews = (await session.execute(select(Review))).scalars().all()
        assert reviews == []


@pytest.mark.asyncio
async def test_batch_review_opportunities_allows_empty_ids(review_client):
    client, async_session, headers = review_client

    response = await client.post(
        "/api/v1/projects/project-review/opportunities/batch-review",
        headers=headers,
        json={"action": "confirm", "ids": []},
    )

    assert response.status_code == 200
    assert response.json()["updated_count"] == 0

    async with async_session() as session:
        reviews = (await session.execute(select(Review))).scalars().all()
        assert reviews == []


@pytest.mark.asyncio
async def test_opportunity_routes_without_token_return_401(review_client):
    client, _, _ = review_client

    list_response = await client.get("/api/v1/projects/project-review/opportunities")
    generate_response = await client.post("/api/v1/projects/project-review/opportunities/generate")
    detail_response = await client.get("/api/v1/projects/project-review/opportunities/card-1")

    assert list_response.status_code == 401
    assert generate_response.status_code == 401
    assert detail_response.status_code == 401


@pytest.mark.asyncio
async def test_batch_review_opportunities_rejects_unknown_action(review_client):
    client, async_session, headers = review_client

    response = await client.post(
        "/api/v1/projects/project-review/opportunities/batch-review",
        headers=headers,
        json={"action": "hacked_status", "ids": ["card-1"]},
    )

    assert response.status_code == 400

    async with async_session() as session:
        card = await session.get(OpportunityCard, "card-1")
        assert card.review_status == "pending"


@pytest.mark.asyncio
async def test_gate_status_returns_blockers_for_standard_project(review_client):
    client, _, headers = review_client

    response = await client.get(
        "/api/v1/projects/project-review/gates",
        headers=headers,
    )

    assert response.status_code == 200
    gates = response.json()["gates"]
    gate_02 = next(gate for gate in gates if gate["code"] == "GATE-02")
    assert gate_02["passed"] is False
    assert any("3-5" in blocker["message"] for blocker in gate_02["blockers"])


@pytest.mark.asyncio
async def test_demo_gate_02_allows_more_than_one_confirmed_card(review_client):
    client, async_session, headers = review_client

    async with async_session() as session:
        project = await session.get(Project, "project-review")
        project.delivery_mode = "demo"
        card = await session.get(OpportunityCard, "card-1")
        card.review_status = "confirmed"
        session.add(
            OpportunityCard(
                id="card-2",
                project_id="project-review",
                title="第二张卡",
                business_issue="issue",
                review_status="confirmed",
            )
        )
        await session.commit()

    response = await client.get(
        "/api/v1/projects/project-review/gates",
        headers=headers,
    )

    gate_02 = next(gate for gate in response.json()["gates"] if gate["code"] == "GATE-02")
    assert gate_02["passed"] is True
