import pytest
from httpx import AsyncClient
import json

from app.main import app
from app.models.job import RawField, InferenceJob
from app.db.session import Base, get_session
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

@pytest.mark.asyncio
async def test_search_fields_by_scenario():
    # Setup tables in memory
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    async def override_get_session():
        async with async_session() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    
    # Insert some dummy fields
    async with async_session() as session:
        session.add(InferenceJob(id="job1", name="job1", raw_input=""))
        session.add(InferenceJob(id="job2", name="job2", raw_input=""))
        session.add(InferenceJob(id="job3", name="job3", raw_input=""))
        await session.flush()
        
        session.add(RawField(job_id="job1", raw_name="身份证", position_index=0, tags=json.dumps(["personal_info"])))
        session.add(RawField(job_id="job2", raw_name="手机号", position_index=0, tags=json.dumps(["contact", "personal_info"])))
        session.add(RawField(job_id="job3", raw_name="订单金额", position_index=0, tags=json.dumps(["transaction"])))
        await session.commit()
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Search for base scenario (which may require 'personal_info' or 'contact')
        response = await client.get("/api/v1/fields/search_by_scenario", params={"scenario_id": "base"})
        assert response.status_code == 200
        data = response.json()
        assert data["scenario_id"] == "base"
        assert "personal_info" in data["matched_tags"] or "contact" in data["matched_tags"]
        
        # Check if the fields are correctly returned
        field_names = [f["raw_name"] for f in data["fields"]]
        assert "身份证" in field_names
        assert "手机号" in field_names
        # Assuming transaction is not in base scenario tag_rules
        if "transaction" not in data["matched_tags"]:
            assert "订单金额" not in field_names

    await engine.dispose()
