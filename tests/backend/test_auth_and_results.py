import json
import pytest
from datetime import datetime
from app.core.security import hash_password, verify_password, create_access_token, decode_access_token
from app.models.job import InferenceJob, JobStatus
from app.models.llm import InferenceResult, ResultType
from app.repositories.jobs import build_job_detail


def test_password_hashing_lifecycle():
    pwd = "my-secure-password-123"
    hashed = hash_password(pwd)
    
    assert hashed.startswith("pbkdf2_sha256$")
    assert verify_password(pwd, hashed) is True
    assert verify_password("wrong-password", hashed) is False
    assert verify_password(pwd, "invalid-hash-string") is False


def test_token_lifecycle():
    data = {"sub": "gawain_user", "role": "admin"}
    token = create_access_token(data, expires_in=10)
    
    # Decode and verify
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "gawain_user"
    assert payload["role"] == "admin"
    assert "exp" in payload
    
    # Verify signature failure with tampered token
    tampered = token + "tampered"
    assert decode_access_token(tampered) is None


def test_build_job_detail_mapping_with_results():
    # Construct a mock job and a mock result
    job = InferenceJob(
        id="f3b9d628-9fa4-4cb4-a1dc-ce62a6b2801f",
        name="Test Data Value inference",
        input_type="paste",
        raw_input="user_id, amount, timestamp",
        goals=json.dumps(["analyse values"]),
        status=JobStatus.succeeded,
        field_count=3,
        created_at=datetime.now()
    )
    
    # Attach results relations
    result_field = InferenceResult(
        result_type=ResultType.single_field,
        payload_json=json.dumps({
            "raw_field": "user_id",
            "normalized_meaning": "用户唯一标识",
            "value_tags": ["PII", "ID"],
            "potential_use": "关联分析",
            "confidence": 0.95,
            "reasoning": "Standard identity field"
        })
    )
    
    result_scen = InferenceResult(
        result_type=ResultType.emergent_scenario,
        payload_json=json.dumps({
            "fields": ["user_id", "amount"],
            "scenario_name": "欺诈检测",
            "business_goals": ["减少资产损失"],
            "logic": "基于用户标识的金额异常监测",
            "outputs": ["fraud_score"],
            "confidence": 0.88,
            "why_combination_matters": "用户和金额联合推理出欺诈概率",
            "data_gaps": []
        })
    )
    
    job.results = [result_field, result_scen]
    
    detail = build_job_detail(job)
    
    assert detail.id == "f3b9d628-9fa4-4cb4-a1dc-ce62a6b2801f"
    assert detail.status == JobStatus.succeeded
    
    # Check loaded results are properly populated
    assert detail.single_field_values is not None
    assert len(detail.single_field_values) == 1
    assert detail.single_field_values[0].raw_field == "user_id"
    assert detail.single_field_values[0].confidence == 0.95
    
    assert detail.emergent_scenarios is not None
    assert len(detail.emergent_scenarios) == 1
    assert detail.emergent_scenarios[0].scenario_name == "欺诈检测"
    assert detail.emergent_scenarios[0].confidence == 0.88


@pytest.mark.asyncio
async def test_job_cascade_deletion():
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
    from app.models.base import Base
    from app.models.job import InferenceJob, RawField, JobStatus
    from app.models.llm import InferenceResult, ResultType
    from sqlalchemy import select

    # 1. Setup in-memory SQLite engine
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        # 2. Insert a job with one raw field and one result
        job = InferenceJob(
            id="a1b2c3d4-e5f6-7a8b-9c0d-e1f2a3b4c5d6",
            name="Cascade Test Job",
            raw_input="test_input",
            status=JobStatus.succeeded
        )
        field = RawField(
            id="f1f2f3f4-f5f6-f7f8-f9f0-f1f2f3f4f5f6",
            raw_name="test_field"
        )
        result = InferenceResult(
            id="r1r2r3r4-r5r6-r7r8-r9r0-r1r2r3r4r5r6",
            result_type=ResultType.single_field,
            payload_json="{}"
        )
        job.raw_fields = [field]
        job.results = [result]

        session.add(job)
        await session.commit()

    # 3. Verify insertion
    async with async_session() as session:
        jobs = (await session.execute(select(InferenceJob))).scalars().all()
        fields = (await session.execute(select(RawField))).scalars().all()
        results = (await session.execute(select(InferenceResult))).scalars().all()
        
        assert len(jobs) == 1
        assert len(fields) == 1
        assert len(results) == 1

        # 4. Perform Cascade Delete
        job_to_delete = await session.get(InferenceJob, "a1b2c3d4-e5f6-7a8b-9c0d-e1f2a3b4c5d6")
        await session.delete(job_to_delete)
        await session.commit()

    # 5. Confirm they are all gone from the DB
    async with async_session() as session:
        jobs_after = (await session.execute(select(InferenceJob))).scalars().all()
        fields_after = (await session.execute(select(RawField))).scalars().all()
        results_after = (await session.execute(select(InferenceResult))).scalars().all()
        
        assert len(jobs_after) == 0
        assert len(fields_after) == 0
        assert len(results_after) == 0

    await engine.dispose()

