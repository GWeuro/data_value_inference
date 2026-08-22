from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.config import settings
from ...db.session import get_session
from ...modeling.contracts import CapabilityStatus
from ...modeling.contracts import CausalEvidence, GateEvidence, GovernanceRef, HumanReviewEvidence
from ...modeling.causal import load_causal_contract
from ...modeling.evaluation import load_dataset_contract, stable_hash
from ...modeling.governance import GovernanceCatalog, GovernanceError
from ...modeling.monitoring import monitoring_alerts
from ...models.evidence import CausalRun, EvidenceArtifact, ModelRun
from ...models.project import Project
from ...models.user import User
from ...schemas.model_runs import (
    CapabilityResumeRequest,
    CapabilityRollbackRequest,
    ConfirmCausalEvidence,
    CreateCausalRun,
    CreateModelRun,
    MonitoringObservation,
    RunResponse,
)
from ...services.evidence_store import EvidenceStore, read_verified_evidence, resolve_governed_file
from .routes_auth import get_current_user


router = APIRouter(prefix="/internal", tags=["internal-model-capabilities"])


def required_status(purpose: str) -> CapabilityStatus:
    return {
        "evaluation": CapabilityStatus.evaluation_approved,
        "shadow": CapabilityStatus.shadow_approved,
        "production": CapabilityStatus.production_approved,
    }[purpose]


async def require_operator_project(
    session: AsyncSession,
    current_user: User,
    project_id: str,
    *,
    lock: bool = False,
) -> Project:
    if current_user.username not in settings.model_operator_user_set:
        raise HTTPException(status_code=403, detail="Model operator access is required")
    project = (
        await session.execute(
            select(Project).where(Project.id == project_id).with_for_update() if lock
            else select(Project).where(Project.id == project_id)
        )
    ).scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


def concrete_rollback_scopes(scope: str) -> tuple[str, ...]:
    return ("champion", "challenger", "causal") if scope == "all" else (scope,)


async def rollback_is_active(session: AsyncSession, project_id: str, scope: str) -> bool:
    from ...models.alpha import OperationAudit

    latest = (
        await session.execute(
            select(OperationAudit)
            .where(
                OperationAudit.project_id == project_id,
                OperationAudit.action == "model_capabilities.rollback_state",
                OperationAudit.target_type == "model_capability_scope",
                OperationAudit.target_id == scope,
            )
            .order_by(OperationAudit.created_at.desc(), OperationAudit.id.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    return bool(latest and (latest.after_json or {}).get("active"))


async def assert_rollback_inactive(session: AsyncSession, project_id: str, scope: str) -> None:
    if await rollback_is_active(session, project_id, scope):
        raise GovernanceError(f"model capability scope is stopped by rollback: {scope}")


async def apply_rollback_state(
    session: AsyncSession,
    *,
    project_id: str,
    scopes: tuple[str, ...],
    active: bool,
    reason: str,
    actor: str,
) -> dict[str, int]:
    from ...models.alpha import OperationAudit

    now = datetime.now(UTC)
    cancelled: dict[str, int] = {}
    for scope in scopes:
        count = 0
        if active and scope in {"champion", "challenger"}:
            profile_clause = (
                ModelRun.worker_profile == "predictive_champion_py311"
                if scope == "champion"
                else ModelRun.worker_profile != "predictive_champion_py311"
            )
            result = await session.execute(
                update(ModelRun)
                .where(
                    ModelRun.project_id == project_id,
                    ModelRun.status.in_(("queued", "running")),
                    profile_clause,
                )
                .values(
                    status="cancelled_by_rollback",
                    finished_at=now,
                    worker_id=None,
                    error_code="CANCELLED_BY_ROLLBACK",
                    error_message=reason,
                )
            )
            count = int(result.rowcount or 0)
        elif active and scope == "causal":
            result = await session.execute(
                update(CausalRun)
                .where(
                    CausalRun.project_id == project_id,
                    CausalRun.status.in_(("queued", "running")),
                )
                .values(
                    status="cancelled_by_rollback",
                    finished_at=now,
                    worker_id=None,
                    error_code="CANCELLED_BY_ROLLBACK",
                    error_message=reason,
                )
            )
            count = int(result.rowcount or 0)
        cancelled[scope] = count
        session.add(
            OperationAudit(
                project_id=project_id,
                actor=actor,
                action="model_capabilities.rollback_state",
                target_type="model_capability_scope",
                target_id=scope,
                before_json={},
                after_json={"active": active, "reason": reason, "cancelled_runs": count},
                created_at=now,
            )
        )
    return cancelled


def validate_purpose(purpose: str) -> None:
    if purpose == "shadow" and not settings.model_shadow_enabled:
        raise HTTPException(status_code=503, detail="Model shadow mode is disabled")


def response(run: ModelRun | CausalRun, kind: str) -> RunResponse:
    return RunResponse(
        id=run.id,
        run_type=kind,
        project_id=run.project_id,
        purpose=run.purpose,
        worker_profile=run.worker_profile,
        status=run.status,
        attempts=run.attempts,
        created_at=run.created_at,
        started_at=run.started_at,
        heartbeat_at=run.heartbeat_at,
        finished_at=run.finished_at,
        result_summary=run.result_summary_json,
        error_code=run.error_code,
        error_message=run.error_message,
    )


def gate_03_snapshot(simulation_run) -> dict:
    return {
        "gate_id": "GATE-03",
        "project_id": simulation_run.project_id,
        "simulation_run_id": simulation_run.id,
        "simulation_status": simulation_run.status,
        "opportunity_id": simulation_run.opportunity_id,
        "method_note": simulation_run.method_note,
        "output_sha256": stable_hash(simulation_run.output_json or {}),
        "updated_at": simulation_run.updated_at.isoformat(),
    }


@router.post("/model-runs", response_model=RunResponse, status_code=202)
async def create_model_run(
    payload: CreateModelRun,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    if not settings.model_capabilities_enabled:
        raise HTTPException(status_code=503, detail="Model capabilities are disabled")
    if payload.worker_profile == "predictive_champion_py311" and not settings.predictive_champion_enabled:
        raise HTTPException(status_code=503, detail="Predictive champion is disabled")
    if payload.worker_profile != "predictive_champion_py311" and not settings.tabular_challenger_enabled:
        raise HTTPException(status_code=503, detail="Tabular challenger is disabled")
    await require_operator_project(session, current_user, payload.project_id, lock=True)
    validate_purpose(payload.purpose)
    if payload.baseline_model_id not in payload.model_ids:
        raise HTTPException(status_code=422, detail="baseline_model_id must be included in model_ids")
    if len(set(payload.model_ids)) != len(payload.model_ids):
        raise HTTPException(status_code=422, detail="model_ids must be unique")
    if payload.config:
        raise HTTPException(status_code=422, detail="non-empty model config is not yet governed")
    try:
        catalog = GovernanceCatalog.default()
        await assert_rollback_inactive(
            session,
            payload.project_id,
            "champion"
            if payload.worker_profile == "predictive_champion_py311"
            else "challenger",
        )
        status = required_status(payload.purpose)
        for model_id in payload.model_ids:
            model = catalog.require_model_status(model_id, status)
            if payload.task_type.value not in set(model.get("task_types") or []):
                raise GovernanceError(f"model {model_id} does not support {payload.task_type.value}")
        if payload.worker_profile == "predictive_champion_py311" and any(
            catalog.model(model_id).get("artifact_id") for model_id in payload.model_ids
        ):
            raise GovernanceError("foundation models require tabular_eval_py311")
        if payload.worker_profile == "tabular_gpu_eval_py311" and payload.device != "cuda":
            raise GovernanceError("tabular_gpu_eval_py311 requires device=cuda")
        if payload.worker_profile != "tabular_gpu_eval_py311" and payload.device != "cpu":
            raise GovernanceError("CUDA execution requires tabular_gpu_eval_py311")
        contract_path = resolve_governed_file(
            Path(settings.model_contract_root),
            payload.contract_key,
            payload.contract_sha256,
        )
        contract = load_dataset_contract(contract_path)
        if contract.target.task_type != payload.task_type:
            raise GovernanceError("request task_type does not match dataset contract")
    except (GovernanceError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    idempotency_key = stable_hash(
        {
            "project_id": payload.project_id,
            "purpose": payload.purpose,
            "worker_profile": payload.worker_profile,
            "device": payload.device,
            "contract_sha256": payload.contract_sha256.removeprefix("sha256:"),
            "data_snapshot_hash": contract.snapshot_sha256.removeprefix("sha256:"),
            "model_ids": sorted(payload.model_ids),
            "baseline_model_id": payload.baseline_model_id,
            "replicate_id": payload.replicate_id,
            "config": payload.config,
        }
    )
    existing = (
        await session.execute(select(ModelRun).where(ModelRun.idempotency_key == idempotency_key))
    ).scalar_one_or_none()
    if existing is not None:
        return response(existing, "predictive")
    now = datetime.now(UTC)
    run = ModelRun(
        project_id=payload.project_id,
        purpose=payload.purpose,
        worker_profile=payload.worker_profile,
        device=payload.device,
        task_type=payload.task_type.value,
        model_ids=payload.model_ids,
        baseline_model_id=payload.baseline_model_id,
        data_snapshot_hash=contract.snapshot_sha256.removeprefix("sha256:"),
        idempotency_key=idempotency_key,
        privacy_class=contract.privacy_class.value,
        retention_until=contract.retention_until,
        contract_key=payload.contract_key,
        contract_sha256=payload.contract_sha256.removeprefix("sha256:"),
        config_json={"replicate_id": payload.replicate_id},
        governance_revision=catalog.policy_revision,
        governance_sha256=catalog.source_fingerprint(),
        status="queued",
        available_at=now,
    )
    session.add(run)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        existing = (
            await session.execute(select(ModelRun).where(ModelRun.idempotency_key == idempotency_key))
        ).scalar_one_or_none()
        if existing is None:
            raise
        return response(existing, "predictive")
    await session.refresh(run)
    return response(run, "predictive")


@router.post("/causal-runs", response_model=RunResponse, status_code=202)
async def create_causal_run(
    payload: CreateCausalRun,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    if not settings.causal_capabilities_enabled:
        raise HTTPException(status_code=503, detail="Causal capabilities are disabled")
    await require_operator_project(session, current_user, payload.project_id, lock=True)
    validate_purpose(payload.purpose)
    try:
        catalog = GovernanceCatalog.default()
        await assert_rollback_inactive(session, payload.project_id, "causal")
        status = required_status(payload.purpose)
        contract_path = resolve_governed_file(
            Path(settings.model_contract_root),
            payload.contract_key,
            payload.contract_sha256,
        )
        contract = load_causal_contract(contract_path)
        catalog.require_model_status("dowhy-linear", status)
        if contract.estimator_strategy == "dowhy_econml":
            catalog.require_model_status("econml-linear-dml", status)
    except (GovernanceError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    idempotency_key = stable_hash(
        {
            "project_id": payload.project_id,
            "purpose": payload.purpose,
            "contract_sha256": payload.contract_sha256.removeprefix("sha256:"),
            "data_snapshot_hash": contract.snapshot_sha256.removeprefix("sha256:"),
            "seed": payload.seed,
        }
    )
    existing = (
        await session.execute(select(CausalRun).where(CausalRun.idempotency_key == idempotency_key))
    ).scalar_one_or_none()
    if existing is not None:
        return response(existing, "causal")
    run = CausalRun(
        project_id=payload.project_id,
        purpose=payload.purpose,
        contract_key=payload.contract_key,
        contract_sha256=payload.contract_sha256.removeprefix("sha256:"),
        data_snapshot_hash=contract.snapshot_sha256.removeprefix("sha256:"),
        idempotency_key=idempotency_key,
        privacy_class=contract.privacy_class.value,
        retention_until=contract.retention_until,
        seed=payload.seed,
        governance_revision=catalog.policy_revision,
        governance_sha256=catalog.source_fingerprint(),
        status="queued",
        available_at=datetime.now(UTC),
    )
    session.add(run)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        existing = (
            await session.execute(select(CausalRun).where(CausalRun.idempotency_key == idempotency_key))
        ).scalar_one_or_none()
        if existing is None:
            raise
        return response(existing, "causal")
    await session.refresh(run)
    return response(run, "causal")


@router.get("/model-runs/{run_id}", response_model=RunResponse)
async def get_model_run(
    run_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    run = await session.get(ModelRun, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Model run not found")
    await require_operator_project(session, current_user, run.project_id)
    return response(run, "predictive")


@router.get("/causal-runs/{run_id}", response_model=RunResponse)
async def get_causal_run(
    run_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    run = await session.get(CausalRun, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Causal run not found")
    await require_operator_project(session, current_user, run.project_id)
    return response(run, "causal")


async def cancel_queued_run(
    session: AsyncSession, current_user: User, run: ModelRun | CausalRun | None, kind: str
) -> RunResponse:
    if run is None:
        raise HTTPException(status_code=404, detail=f"{kind.title()} run not found")
    await require_operator_project(session, current_user, run.project_id)
    if run.status != "queued":
        raise HTTPException(status_code=409, detail="Only queued runs can be cancelled")
    run.status = "cancelled"
    run.finished_at = datetime.now(UTC)
    await session.commit()
    await session.refresh(run)
    return response(run, kind)


@router.post("/model-runs/{run_id}/cancel", response_model=RunResponse)
async def cancel_model_run(
    run_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    return await cancel_queued_run(session, current_user, await session.get(ModelRun, run_id), "predictive")


@router.post("/causal-runs/{run_id}/cancel", response_model=RunResponse)
async def cancel_causal_run(
    run_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    return await cancel_queued_run(session, current_user, await session.get(CausalRun, run_id), "causal")


@router.get("/evidence-artifacts")
async def list_evidence_artifacts(
    project_id: str = Query(min_length=1),
    source_run_id: str | None = None,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    await require_operator_project(session, current_user, project_id)
    statement = select(EvidenceArtifact).where(EvidenceArtifact.project_id == project_id)
    if source_run_id:
        statement = statement.where(EvidenceArtifact.source_run_id == source_run_id)
    artifacts = (await session.execute(statement.order_by(EvidenceArtifact.created_at))).scalars().all()
    return [
        {
            "id": artifact.id,
            "source_run_type": artifact.source_run_type,
            "source_run_id": artifact.source_run_id,
            "evidence_id": artifact.evidence_id,
            "parent_evidence_id": artifact.parent_evidence_id,
            "evidence_type": artifact.evidence_type,
            "schema_version": artifact.schema_version,
            "storage_uri": artifact.storage_uri,
            "sha256": artifact.sha256,
            "size_bytes": artifact.size_bytes,
            "policy_revision": artifact.policy_revision,
            "privacy_class": artifact.privacy_class,
            "retention_until": artifact.retention_until,
            "metadata": artifact.metadata_json,
        }
        for artifact in artifacts
    ]


@router.get("/projects/{project_id}/gate-03-snapshot")
async def get_gate_03_snapshot(
    project_id: str,
    simulation_run_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    from ...models.alpha import SimulationRun

    await require_operator_project(session, current_user, project_id)
    simulation = await session.get(SimulationRun, simulation_run_id)
    if (
        simulation is None
        or simulation.project_id != project_id
        or simulation.status != "succeeded"
    ):
        raise HTTPException(status_code=404, detail="Successful simulation run not found")
    snapshot = gate_03_snapshot(simulation)
    return {"snapshot": snapshot, "snapshot_sha256": stable_hash(snapshot)}


@router.post("/evidence-artifacts/{artifact_id}/confirm-causal", status_code=201)
async def confirm_causal_evidence(
    artifact_id: str,
    payload: ConfirmCausalEvidence,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    from ...models.alpha import OperationAudit, Review, SimulationRun

    artifact = await session.get(EvidenceArtifact, artifact_id)
    if artifact is None or artifact.evidence_type != "causal_evidence":
        raise HTTPException(status_code=404, detail="Causal evidence artifact not found")
    await require_operator_project(session, current_user, artifact.project_id)
    source_run = await session.get(CausalRun, artifact.source_run_id)
    if (
        artifact.source_run_type != "causal"
        or source_run is None
        or source_run.status != "succeeded"
        or source_run.purpose != "production"
    ):
        raise HTTPException(
            status_code=409,
            detail="Only evidence from a succeeded production causal run can be confirmed",
        )
    existing = (
        await session.execute(
            select(EvidenceArtifact).where(
                EvidenceArtifact.parent_evidence_id == artifact.evidence_id
            )
        )
    ).scalar_one_or_none()
    if existing is not None:
        return {
            "artifact_id": existing.id,
            "evidence_id": existing.evidence_id,
            "status": "already_confirmed",
        }
    try:
        evidence = CausalEvidence.model_validate_json(
            read_verified_evidence(
                Path(settings.model_evidence_root), artifact.storage_uri, artifact.sha256
            )
        )
        if evidence.status != "accepted":
            raise GovernanceError("only accepted technical causal evidence can be confirmed")
        if artifact.policy_revision != GovernanceCatalog.default().policy_revision:
            raise GovernanceError("causal evidence policy revision is stale")
        if artifact.retention_until <= datetime.now(UTC):
            raise GovernanceError("causal evidence retention period has expired")
        if evidence.identification.dag_revision != payload.dag_revision:
            raise GovernanceError("reviewed DAG revision does not match causal evidence")
        catalog = GovernanceCatalog.default()
        catalog.require_model_status("dowhy-linear", CapabilityStatus.production_approved)
        if evidence.provenance.econml_version is not None:
            catalog.require_model_status(
                "econml-linear-dml", CapabilityStatus.production_approved
            )
    except (GovernanceError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    simulation = await session.get(SimulationRun, payload.simulation_run_id)
    if (
        simulation is None
        or simulation.project_id != artifact.project_id
        or simulation.status != "succeeded"
    ):
        raise HTTPException(status_code=409, detail="GATE-03 is blocked: matching simulation required")
    gate_snapshot = gate_03_snapshot(simulation)
    gate_snapshot_sha256 = stable_hash(gate_snapshot)
    if gate_snapshot_sha256 != payload.gate_snapshot_sha256.removeprefix("sha256:"):
        raise HTTPException(status_code=409, detail="GATE-03 snapshot has changed; review it again")
    review = Review(
        project_id=artifact.project_id,
        target_type="causal_evidence",
        target_id=artifact.evidence_id,
        target_version_id=evidence.identification.dag_revision,
        action="confirm",
        before_json={"human_review": evidence.human_review.model_dump(mode="json")},
        after_json={
            "human_review": "confirmed",
            "gate": "passed",
            "gate_snapshot_sha256": gate_snapshot_sha256,
        },
        comment=payload.comment,
        reviewer_role=payload.reviewer_role,
        review_source="human",
        created_by=current_user.username,
    )
    session.add(review)
    await session.flush()
    confirmed_id = f"cev-{uuid.uuid4()}"
    confirmed = CausalEvidence.model_validate(
        evidence.model_copy(
            update={
                "evidence_id": confirmed_id,
                "governance": GovernanceRef(
                    policy_revision=catalog.policy_revision,
                    capability_status=CapabilityStatus.production_approved,
                    approval_id=f"catalog:{catalog.source_fingerprint()}",
                ),
                "human_review": HumanReviewEvidence(
                    status="confirmed", review_id=review.id, version_valid=True
                ),
                "gate": GateEvidence(
                    gate_id="GATE-03",
                    status="passed",
                    snapshot_sha256=gate_snapshot_sha256,
                    source_id=simulation.id,
                ),
            }
        ).model_dump(mode="json")
    )
    raw = confirmed.model_dump_json(indent=2).encode()
    stored = EvidenceStore(Path(settings.model_evidence_root)).put(
        project_id=artifact.project_id,
        run_type="causal_confirmation",
        run_id=review.id,
        filename=f"{confirmed_id}.json",
        payload=raw,
    )
    confirmed_artifact = EvidenceArtifact(
        project_id=artifact.project_id,
        source_run_type="causal_confirmation",
        source_run_id=artifact.source_run_id,
        evidence_id=confirmed_id,
        parent_evidence_id=artifact.evidence_id,
        evidence_type="causal_evidence",
        schema_version="1.0",
        storage_uri=stored.storage_uri,
        sha256=stored.sha256,
        size_bytes=stored.size_bytes,
        policy_revision=catalog.policy_revision,
        privacy_class=artifact.privacy_class,
        retention_until=artifact.retention_until,
        metadata_json={
            "status": "accepted",
            "gate": "passed",
            "review_id": review.id,
            "parent_evidence_id": artifact.evidence_id,
            "gate_snapshot_sha256": gate_snapshot_sha256,
            "simulation_run_id": simulation.id,
        },
    )
    session.add(confirmed_artifact)
    session.add(
        OperationAudit(
            project_id=artifact.project_id,
            actor=current_user.username,
            action="causal_evidence.confirm",
            target_type="causal_evidence",
            target_id=confirmed_id,
            before_json={"parent_evidence_id": artifact.evidence_id},
            after_json={
                "review_id": review.id,
                "gate": "passed",
                "gate_snapshot_sha256": gate_snapshot_sha256,
            },
        )
    )
    await session.commit()
    await session.refresh(confirmed_artifact)
    return {
        "artifact_id": confirmed_artifact.id,
        "evidence_id": confirmed_id,
        "review_id": review.id,
        "status": "confirmed",
    }


@router.post("/model-capabilities/rollback")
async def rollback_model_capabilities(
    payload: CapabilityRollbackRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    await require_operator_project(session, current_user, payload.project_id, lock=True)
    scopes = concrete_rollback_scopes(payload.scope)
    cancelled = await apply_rollback_state(
        session,
        project_id=payload.project_id,
        scopes=scopes,
        active=True,
        reason=payload.reason,
        actor=current_user.username,
    )
    await session.commit()
    return {
        "status": "rollback_active",
        "project_id": payload.project_id,
        "scopes": list(scopes),
        "cancelled_runs": cancelled,
    }


@router.post("/model-capabilities/resume")
async def resume_model_capabilities(
    payload: CapabilityResumeRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    await require_operator_project(session, current_user, payload.project_id, lock=True)
    scopes = concrete_rollback_scopes(payload.scope)
    await apply_rollback_state(
        session,
        project_id=payload.project_id,
        scopes=scopes,
        active=False,
        reason=payload.reason,
        actor=current_user.username,
    )
    await session.commit()
    return {
        "status": "rollback_cleared",
        "project_id": payload.project_id,
        "scopes": list(scopes),
    }


@router.post("/model-capabilities/monitor")
async def ingest_model_monitoring_observation(
    payload: MonitoringObservation,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    from ...models.alpha import OperationAudit

    await require_operator_project(session, current_user, payload.project_id, lock=True)
    alerts = monitoring_alerts(
        **payload.model_dump(
            exclude={"project_id", "scope", "auto_rollback"},
            mode="python",
        )
    )
    observation = payload.model_dump(mode="json")
    observation["alerts"] = [alert.__dict__ for alert in alerts]
    session.add(
        OperationAudit(
            project_id=payload.project_id,
            actor=current_user.username,
            action="model_capabilities.monitor",
            target_type="model_capability_scope",
            target_id=payload.scope,
            before_json={},
            after_json=observation,
            created_at=datetime.now(UTC),
        )
    )
    cancelled: dict[str, int] = {}
    if alerts and payload.auto_rollback:
        cancelled = await apply_rollback_state(
            session,
            project_id=payload.project_id,
            scopes=(payload.scope,),
            active=True,
            reason="; ".join(alert.code for alert in alerts),
            actor=current_user.username,
        )
    await session.commit()
    return {
        "status": "critical" if alerts else "healthy",
        "alerts": [alert.__dict__ for alert in alerts],
        "automatic_rollback": bool(alerts and payload.auto_rollback),
        "cancelled_runs": cancelled,
    }


@router.get("/model-capabilities/status")
async def model_capability_status(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    project_id: str | None = None,
):
    if current_user.username not in settings.model_operator_user_set:
        raise HTTPException(status_code=403, detail="Model operator access is required")
    catalog = GovernanceCatalog.default()
    queue_counts = {}
    for name, model in (("predictive", ModelRun), ("causal", CausalRun)):
        rows = (
            await session.execute(select(model.status, func.count()).group_by(model.status))
        ).all()
        queue_counts[name] = {status: count for status, count in rows}
    rollback_controls = None
    if project_id is not None:
        await require_operator_project(session, current_user, project_id)
        rollback_controls = {
            scope: await rollback_is_active(session, project_id, scope)
            for scope in ("champion", "challenger", "causal")
        }
    return {
        "predictive_enabled": settings.model_capabilities_enabled,
        "predictive_champion_enabled": settings.predictive_champion_enabled,
        "tabular_challenger_enabled": settings.tabular_challenger_enabled,
        "causal_enabled": settings.causal_capabilities_enabled,
        "shadow_enabled": settings.model_shadow_enabled,
        "policy_revision": catalog.policy_revision,
        "catalog_sha256": catalog.source_fingerprint(),
        "runtime_auto_download_allowed": False,
        "run_counts": queue_counts,
        "rollback_controls": rollback_controls,
    }
