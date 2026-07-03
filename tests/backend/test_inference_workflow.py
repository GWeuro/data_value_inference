import json
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.errors import APIError
from app.models.base import Base
from sqlalchemy import select
from app.models.job import InferenceJob, JobStatus, RawField
from app.models.llm import InferenceResult
from app.workflows.inference_workflow import run_inference


@pytest.mark.asyncio
async def test_run_inference_marks_field_parse_errors_failed():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    job_id = str(uuid4())
    async with async_session() as session:
        session.add(
            InferenceJob(
                id=job_id,
                name="too few fields",
                raw_input="生物多样性，昆虫种类",
                goals=json.dumps(["使用场景"], ensure_ascii=False),
                status=JobStatus.created,
            )
        )
        await session.commit()

        with pytest.raises(APIError) as exc_info:
            await run_inference(UUID(job_id), session)

        assert exc_info.value.detail["error"]["code"] == "FIELD_COUNT_TOO_FEW"
        await session.commit()

    async with async_session() as session:
        job = await session.get(InferenceJob, job_id)
        assert job is not None
        assert job.status == JobStatus.failed
        assert job.error_code == "FIELD_COUNT_TOO_FEW"
        assert job.error_message == "字段少于 3 个"
        assert job.duration_ms is not None

    await engine.dispose()


@pytest.mark.asyncio
async def test_run_inference_returns_base_scenario_trace():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    job_id = str(uuid4())
    async with async_session() as session:
        session.add(
            InferenceJob(
                id=job_id,
                name="base scenario trace",
                raw_input="用户ID，订单状态，手机号，城市",
                goals=json.dumps(["使用场景"], ensure_ascii=False),
                status=JobStatus.created,
            )
        )
        await session.commit()

        response = await run_inference(UUID(job_id), session)

        assert response.scenario_ids == ["base"]
        assert response.plugin_trace
        assert response.plugin_trace[0]["scenario_id"] == "base"
        assert response.plugin_trace[0]["tag_rule_count"] > 0

        # Verify RawField tags were populated
        stmt = select(RawField).where(RawField.job_id == job_id)
        result = await session.execute(stmt)
        fields = result.scalars().all()
        assert len(fields) == 4
        for field in fields:
            assert field.tags is not None
            assert field.tag_evidence is not None

    await engine.dispose()
