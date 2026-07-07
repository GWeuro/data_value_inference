import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.session import Base, get_session
from app.main import app
from app.models.opportunity import OpportunityCard
from app.models.project import Project
from app.models.valuation import ValuationVariable


@pytest.mark.asyncio
async def test_generate_report_uses_named_valuation_variables():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async def override_get_session():
        async with async_session() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    async with async_session() as session:
        session.add(Project(id="project1", name="测试项目", client_name="CLIENT-A", industry="电力"))
        session.add(
            OpportunityCard(
                project_id="project1",
                title="机会1",
                business_issue="summary",
                review_status="confirmed",
            )
        )
        session.add(
            OpportunityCard(
                id="opp-2",
                project_id="project1",
                title="机会2",
                business_issue="summary",
                review_status="pending",
            )
        )
        session.add_all(
            [
                ValuationVariable(project_id="project1", opportunity_id="opp-2", variable="A 单次业务动作价值", lower=1, upper=1, unit="CNY/次", source="test"),
                ValuationVariable(project_id="project1", opportunity_id="opp-2", variable="F 年发生频次", lower=1, upper=1, unit="次/年", source="test"),
                ValuationVariable(project_id="project1", variable="干扰变量", lower=999, upper=999, unit="x", source="test"),
                ValuationVariable(project_id="project1", variable="F 年发生频次", lower=12000, upper=18000, unit="次/年", source="test"),
                ValuationVariable(project_id="project1", variable="DELTA_P 判断改善区间", lower=0.65, upper=0.78, unit="比例", source="test"),
                ValuationVariable(project_id="project1", variable="E 可审计系数", lower=0.8, upper=0.9, unit="比例", source="test"),
                ValuationVariable(project_id="project1", variable="A 单次业务动作价值", lower=300, upper=800, unit="CNY/次", source="test"),
            ]
        )
        await session.commit()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/projects/project1/reports/generate")

    assert response.status_code == 200
    content = response.json()["content"]
    assert "1,872,000 - 10,108,800 CNY/年" in content
    assert "包含 1 个已确认机会" in content

    app.dependency_overrides.clear()
    await engine.dispose()
