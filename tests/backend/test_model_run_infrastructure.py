from datetime import UTC, datetime
import hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.v1.routes_model_runs import (
    apply_rollback_state,
    create_model_run,
    rollback_is_active,
)
from app.core.config import settings
from app.db.session import Base
from app.models.evidence import CausalRun, EvidenceArtifact, ModelRun
from app.models.alpha import OperationAudit  # noqa: F401 -- registers rollback audit table
from app.models.opportunity import OpportunityCard  # noqa: F401 -- resolves alpha foreign keys
from app.models.report import AssetVersion  # noqa: F401 -- resolves alpha foreign keys
from app.models.project import Project
from app.models.user import User
from app.modeling.governance import GovernanceError
from app.modeling.governance import GovernanceCatalog
from app.modeling import worker
from app.repositories.model_runs import claim_next_run, finish_run
from app.schemas.model_runs import CreateModelRun
from app.services.agent_evidence import load_project_agent_evidence
from app.services.evidence_store import EvidenceStore, resolve_governed_file


def test_model_evidence_tables_are_registered() -> None:
    assert {"model_runs", "causal_runs", "evidence_artifacts"}.issubset(Base.metadata.tables)
    assert {"status", "heartbeat_at", "governance_sha256"}.issubset(
        Base.metadata.tables["model_runs"].columns.keys()
    )


def test_evidence_store_is_immutable_idempotent_and_path_safe(tmp_path: Path) -> None:
    store = EvidenceStore(tmp_path / "evidence")
    first = store.put(
        project_id="project-1",
        run_type="predictive",
        run_id="run-1",
        filename="evidence.json",
        payload=b"approved",
    )
    second = store.put(
        project_id="project-1",
        run_type="predictive",
        run_id="run-1",
        filename="evidence.json",
        payload=b"approved",
    )
    assert first == second
    with pytest.raises(GovernanceError):
        store.put(
            project_id="../escape",
            run_type="predictive",
            run_id="run-1",
            filename="evidence.json",
            payload=b"approved",
        )


def test_evidence_store_never_overwrites_a_concurrent_writer(tmp_path: Path) -> None:
    store = EvidenceStore(tmp_path / "evidence")

    def write(payload: bytes):
        try:
            return store.put(
                project_id="project-1",
                run_type="predictive",
                run_id="run-1",
                filename="evidence.json",
                payload=payload,
            )
        except GovernanceError:
            return None

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(write, (b"first", b"second")))
    assert sum(result is not None for result in results) == 1
    assert (tmp_path / "evidence/project-1/predictive/run-1/evidence.json").read_bytes() in {
        b"first",
        b"second",
    }


def test_governed_contract_resolution_rejects_escape_and_hash_mismatch(tmp_path: Path) -> None:
    root = tmp_path / "contracts"
    root.mkdir()
    contract = root / "contract.yml"
    contract.write_bytes(b"contract")
    digest = hashlib.sha256(b"contract").hexdigest()
    assert resolve_governed_file(root, "contract.yml", digest) == contract
    with pytest.raises(GovernanceError, match="escapes"):
        resolve_governed_file(root, "../outside.yml", digest)
    with pytest.raises(GovernanceError, match="SHA-256"):
        resolve_governed_file(root, "contract.yml", "a" * 64)


@pytest.mark.asyncio
async def test_run_queue_claim_and_finish_are_short_transactions() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    async with sessions() as session:
        project = Project(id="project-queue", name="Queue project")
        session.add(project)
        session.add(
            ModelRun(
                id="run-queue",
                project_id=project.id,
                purpose="evaluation",
                worker_profile="predictive_champion_py311",
                device="cpu",
                task_type="binary_classification",
                model_ids=["xgboost-cpu"],
                baseline_model_id="xgboost-cpu",
                data_snapshot_hash="c" * 64,
                idempotency_key="d" * 64,
                privacy_class="internal",
                retention_until=datetime(2027, 8, 13, tzinfo=UTC),
                contract_key="contract.yml",
                contract_sha256="a" * 64,
                config_json={},
                governance_revision="policy",
                governance_sha256="b" * 64,
                status="queued",
                available_at=datetime.now(UTC),
            )
        )
        await session.commit()
    async with sessions() as session:
        run = await claim_next_run(session, "predictive", "worker-1")
        assert run is not None
        assert run.status == "running"
        assert run.attempts == 1
    async with sessions() as session:
        await finish_run(
            session,
            "predictive",
            "run-queue",
            "different-worker",
            status="succeeded",
            summary={"wrong": True},
        )
    async with sessions() as session:
        still_owned = await session.get(ModelRun, "run-queue")
        assert still_owned and still_owned.status == "running"
        assert still_owned.worker_id == "worker-1"
    async with sessions() as session:
        await finish_run(
            session,
            "predictive",
            "run-queue",
            "worker-1",
            status="succeeded",
            summary={"ok": True},
        )
    async with sessions() as session:
        run = await session.get(ModelRun, "run-queue")
        assert run and run.status == "succeeded"
        assert run.result_summary_json == {"ok": True}
    await engine.dispose()


@pytest.mark.asyncio
async def test_rollback_cancels_inflight_run_and_persists_kill_switch() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    async with sessions() as session:
        project = Project(id="project-rollback", name="Rollback project")
        session.add(project)
        session.add(
            ModelRun(
                id="run-rollback",
                project_id=project.id,
                purpose="shadow",
                worker_profile="tabular_eval_py311",
                device="cpu",
                task_type="binary_classification",
                model_ids=["tabicl-v2-classifier"],
                baseline_model_id="xgboost-cpu",
                data_snapshot_hash="c" * 64,
                idempotency_key="e" * 64,
                privacy_class="internal",
                retention_until=datetime(2027, 8, 13, tzinfo=UTC),
                contract_key="contract.yml",
                contract_sha256="a" * 64,
                config_json={},
                governance_revision="policy",
                governance_sha256="b" * 64,
                status="running",
                available_at=datetime.now(UTC),
                worker_id="worker-1",
            )
        )
        await session.commit()
        cancelled = await apply_rollback_state(
            session,
            project_id=project.id,
            scopes=("challenger",),
            active=True,
            reason="drift threshold exceeded",
            actor="operator",
        )
        await session.commit()
        assert cancelled == {"challenger": 1}
        assert await rollback_is_active(session, project.id, "challenger") is True
        run = await session.get(ModelRun, "run-rollback")
        assert run and run.status == "cancelled_by_rollback"
        assert run.worker_id is None

        await apply_rollback_state(
            session,
            project_id=project.id,
            scopes=("challenger",),
            active=False,
            reason="operator approved resume",
            actor="operator",
        )
        await session.commit()
        assert await rollback_is_active(session, project.id, "challenger") is False
    await engine.dispose()


@pytest.mark.asyncio
async def test_worker_commits_artifact_and_success_state_together(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    async with sessions() as session:
        project = Project(id="project-atomic", name="Atomic project")
        run = ModelRun(
            id="run-atomic",
            project_id=project.id,
            purpose="production",
            worker_profile="predictive_champion_py311",
            device="cpu",
            task_type="binary_classification",
            model_ids=["xgboost-cpu"],
            baseline_model_id="xgboost-cpu",
            data_snapshot_hash="c" * 64,
            idempotency_key="f" * 64,
            privacy_class="internal",
            retention_until=datetime(2027, 8, 13, tzinfo=UTC),
            contract_key="contract.yml",
            contract_sha256="a" * 64,
            config_json={},
            governance_revision="policy",
            governance_sha256="b" * 64,
            status="running",
            attempts=1,
            worker_id="worker-atomic",
            available_at=datetime.now(UTC),
        )
        session.add_all([project, run])
        await session.commit()
    monkeypatch.setattr(worker, "SessionLocal", sessions)
    monkeypatch.setattr(settings, "model_evidence_root", str(tmp_path / "evidence"))
    monkeypatch.setattr(
        worker,
        "compute_predictive",
        lambda _run: [
            (
                "xgboost-cpu.model_evidence.json",
                b'{"evidence_id":"mev-atomic"}',
                {
                    "evidence_id": "mev-atomic",
                    "model_id": "xgboost-cpu",
                    "status": "accepted",
                    "fallback_to_baseline": False,
                },
            )
        ],
    )
    summary = await worker.process_predictive(run, "worker-atomic")
    assert summary["models_evaluated"] == 1
    async with sessions() as session:
        persisted_run = await session.get(ModelRun, run.id)
        artifacts = (await session.execute(select(EvidenceArtifact))).scalars().all()
        assert persisted_run and persisted_run.status == "succeeded"
        assert persisted_run.result_summary_json == summary
        assert len(artifacts) == 1
        assert artifacts[0].source_run_id == run.id
    await engine.dispose()


@pytest.mark.asyncio
async def test_agent_ignores_artifacts_from_cancelled_nonproduction_or_stale_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    catalog = GovernanceCatalog.default()
    monkeypatch.setattr(settings, "model_evidence_root", str(tmp_path / "evidence"))
    async with sessions() as session:
        project = Project(id="project-filter", name="Filter project")
        cancelled = ModelRun(
            id="run-cancelled",
            project_id=project.id,
            purpose="production",
            worker_profile="predictive_champion_py311",
            device="cpu",
            task_type="binary_classification",
            model_ids=["xgboost-cpu"],
            baseline_model_id="xgboost-cpu",
            data_snapshot_hash="c" * 64,
            idempotency_key="1" * 64,
            privacy_class="internal",
            retention_until=datetime(2027, 8, 13, tzinfo=UTC),
            contract_key="contract.yml",
            contract_sha256="a" * 64,
            config_json={},
            governance_revision=catalog.policy_revision,
            governance_sha256=catalog.source_fingerprint(),
            status="cancelled_by_rollback",
            attempts=1,
            available_at=datetime.now(UTC),
        )
        evaluation = ModelRun(
            id="run-evaluation",
            project_id=project.id,
            purpose="evaluation",
            worker_profile="predictive_champion_py311",
            device="cpu",
            task_type="binary_classification",
            model_ids=["xgboost-cpu"],
            baseline_model_id="xgboost-cpu",
            data_snapshot_hash="e" * 64,
            idempotency_key="2" * 64,
            privacy_class="internal",
            retention_until=datetime(2027, 8, 13, tzinfo=UTC),
            contract_key="contract.yml",
            contract_sha256="a" * 64,
            config_json={},
            governance_revision=catalog.policy_revision,
            governance_sha256=catalog.source_fingerprint(),
            status="succeeded",
            attempts=1,
            available_at=datetime.now(UTC),
        )
        stale = ModelRun(
            id="run-stale",
            project_id=project.id,
            purpose="production",
            worker_profile="predictive_champion_py311",
            device="cpu",
            task_type="binary_classification",
            model_ids=["xgboost-cpu"],
            baseline_model_id="xgboost-cpu",
            data_snapshot_hash="f" * 64,
            idempotency_key="3" * 64,
            privacy_class="internal",
            retention_until=datetime(2027, 8, 13, tzinfo=UTC),
            contract_key="contract.yml",
            contract_sha256="a" * 64,
            config_json={},
            governance_revision=catalog.policy_revision,
            governance_sha256="0" * 64,
            status="succeeded",
            attempts=1,
            available_at=datetime.now(UTC),
        )
        cancelled_artifact = EvidenceArtifact(
            project_id=project.id,
            source_run_type="predictive",
            source_run_id=cancelled.id,
            evidence_id="mev-cancelled",
            evidence_type="model_evidence",
            storage_uri="missing/evidence.json",
            sha256="d" * 64,
            size_bytes=1,
            policy_revision=catalog.policy_revision,
            privacy_class="internal",
            retention_until=datetime(2027, 8, 13, tzinfo=UTC),
            metadata_json={"status": "accepted"},
        )
        evaluation_artifact = EvidenceArtifact(
            project_id=project.id,
            source_run_type="predictive",
            source_run_id=evaluation.id,
            evidence_id="mev-evaluation",
            evidence_type="model_evidence",
            storage_uri="missing/evaluation.json",
            sha256="e" * 64,
            size_bytes=1,
            policy_revision=catalog.policy_revision,
            privacy_class="internal",
            retention_until=datetime(2027, 8, 13, tzinfo=UTC),
            metadata_json={"status": "accepted"},
        )
        stale_artifact = EvidenceArtifact(
            project_id=project.id,
            source_run_type="predictive",
            source_run_id=stale.id,
            evidence_id="mev-stale",
            evidence_type="model_evidence",
            storage_uri="missing/stale.json",
            sha256="f" * 64,
            size_bytes=1,
            policy_revision=catalog.policy_revision,
            privacy_class="internal",
            retention_until=datetime(2027, 8, 13, tzinfo=UTC),
            metadata_json={"status": "accepted"},
        )
        session.add_all(
            [
                project,
                cancelled,
                evaluation,
                stale,
                cancelled_artifact,
                evaluation_artifact,
                stale_artifact,
            ]
        )
        await session.commit()
        assert await load_project_agent_evidence(session, project.id) == ([], [])
    await engine.dispose()


@pytest.mark.asyncio
async def test_internal_api_blocks_unapproved_evaluation_and_production(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    contract_root = tmp_path / "contracts"
    contract_root.mkdir()
    contract = contract_root / "contract.yml"
    contract.write_bytes(b"fixed-contract")
    digest = hashlib.sha256(contract.read_bytes()).hexdigest()
    monkeypatch.setattr(settings, "model_capabilities_enabled", True)
    monkeypatch.setattr(settings, "predictive_champion_enabled", True)
    monkeypatch.setattr(settings, "model_operator_users", "operator")
    monkeypatch.setattr(settings, "model_contract_root", str(contract_root))
    operator = User(id="operator-id", username="operator", hashed_password="unused")
    async with sessions() as session:
        session.add(Project(id="project-api", name="API project"))
        await session.commit()
        for purpose, required in (
            ("evaluation", "requires evaluation_approved"),
            ("production", "requires production_approved"),
        ):
            with pytest.raises(HTTPException, match=required):
                await create_model_run(
                    CreateModelRun(
                        project_id="project-api",
                        purpose=purpose,
                        worker_profile="predictive_champion_py311",
                        task_type="binary_classification",
                        model_ids=["xgboost-cpu"],
                        baseline_model_id="xgboost-cpu",
                        contract_key="contract.yml",
                        contract_sha256=digest,
                    ),
                    session,
                    operator,
                )
    await engine.dispose()
