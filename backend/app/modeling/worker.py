from __future__ import annotations

import asyncio
import logging
import os
import socket
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import settings
from ..db.session import SessionLocal
from ..models.evidence import CausalRun, EvidenceArtifact, ModelRun
from ..models.project import Project  # noqa: F401 -- resolves worker-side foreign keys
from ..repositories.model_runs import claim_next_run, finish_run, heartbeat_run, requeue_stale_runs
from ..services.evidence_store import EvidenceStore, resolve_governed_file
from .contracts import CausalEvidence, ModelEvidence
from .governance import GovernanceCatalog, GovernanceError


REPO_ROOT = Path(__file__).resolve().parents[3]
LOCKS = {
    "predictive_champion_py311": REPO_ROOT / "requirements/model/predictive-champion.lock",
    "tabular_eval_py311": REPO_ROOT / "requirements/model/tabular-eval.lock",
    "tabular_gpu_eval_py311": REPO_ROOT / "requirements/model/tabular-gpu-eval.lock",
    "causal_eval_py311": REPO_ROOT / "requirements/model/causal-eval.lock",
}
logger = logging.getLogger(__name__)


def worker_id(kind: str) -> str:
    return f"{kind}:{socket.gethostname()}:{uuid.uuid4()}"


def assert_policy_is_current(run: ModelRun | CausalRun, catalog: GovernanceCatalog) -> None:
    if run.governance_revision != catalog.policy_revision or run.governance_sha256 != catalog.source_fingerprint():
        raise GovernanceError("run was queued under a different governance policy; explicit resubmission is required")


async def persist_artifact(
    session: AsyncSession,
    *,
    run: ModelRun | CausalRun,
    run_type: str,
    evidence_type: str,
    filename: str,
    payload: bytes,
    metadata: dict,
) -> EvidenceArtifact:
    stored = EvidenceStore(Path(settings.model_evidence_root)).put(
        project_id=run.project_id,
        run_type=run_type,
        run_id=f"{run.id}-attempt-{run.attempts}",
        filename=filename,
        payload=payload,
    )
    existing = (
        await session.execute(select(EvidenceArtifact).where(EvidenceArtifact.storage_uri == stored.storage_uri))
    ).scalar_one_or_none()
    if existing is not None:
        if existing.sha256 != stored.sha256 or existing.source_run_id != run.id:
            raise GovernanceError("evidence artifact URI already belongs to different content")
        return existing
    artifact = EvidenceArtifact(
        project_id=run.project_id,
        source_run_type=run_type,
        source_run_id=run.id,
        evidence_id=str(metadata["evidence_id"]),
        evidence_type=evidence_type,
        schema_version="1.0",
        storage_uri=stored.storage_uri,
        sha256=stored.sha256,
        size_bytes=stored.size_bytes,
        policy_revision=run.governance_revision,
        privacy_class=run.privacy_class,
        retention_until=run.retention_until,
        metadata_json=metadata,
    )
    session.add(artifact)
    await session.flush()
    return artifact


async def assert_run_owned(
    session: AsyncSession,
    run: ModelRun | CausalRun,
    identity: str,
) -> ModelRun | CausalRun:
    current = await session.get(type(run), run.id, with_for_update=True)
    if (
        current is None
        or current.status != "running"
        or current.worker_id != identity
        or current.attempts != run.attempts
    ):
        raise GovernanceError("worker no longer owns this run attempt")
    return current


async def existing_artifact_summary(
    session: AsyncSession, run: ModelRun | CausalRun, run_type: str
) -> dict | None:
    artifacts = (
        await session.execute(
            select(EvidenceArtifact).where(
                EvidenceArtifact.source_run_type == run_type,
                EvidenceArtifact.source_run_id == run.id,
            )
        )
    ).scalars().all()
    if not artifacts:
        return None
    expected = len(run.model_ids) if isinstance(run, ModelRun) else 1
    if len(artifacts) != expected:
        raise GovernanceError("run has a partial committed evidence set and requires manual review")
    return {
        "artifacts": [
            {"id": artifact.id, **artifact.metadata_json} for artifact in artifacts
        ],
        **(
            {"models_evaluated": len(artifacts)}
            if isinstance(run, ModelRun)
            else {"gate": artifacts[0].metadata_json.get("gate")}
        ),
    }


def compute_predictive(run: ModelRun) -> list[tuple[str, bytes, dict]]:
    catalog = GovernanceCatalog.default()
    assert_policy_is_current(run, catalog)
    catalog.validate_installed_profile(run.worker_profile)
    contract = resolve_governed_file(Path(settings.model_contract_root), run.contract_key, run.contract_sha256)
    lock = LOCKS[run.worker_profile]
    with tempfile.TemporaryDirectory(prefix=f"dvi-model-{run.id}-") as directory:
        output_root = Path(directory)
        command = [
            sys.executable,
            str(REPO_ROOT / "scripts/run_tabular_evaluation.py"),
            str(contract),
            "--output-root",
            str(output_root),
            "--environment-lock",
            str(lock),
            "--artifact-root",
            str(Path(settings.model_artifact_root)),
            "--baseline",
            run.baseline_model_id,
            "--models",
            *list(run.model_ids),
            "--device",
            run.device,
            "--replicate-id",
            str((run.config_json or {}).get("replicate_id", 1)),
        ]
        _run_isolated(command, "predictive")
        outputs = [output_root / f"{model_id}.model_evidence.json" for model_id in run.model_ids]
        validated: list[tuple[str, bytes, dict]] = []
        parsed: dict[str, ModelEvidence] = {}
        for output in outputs:
            evidence = ModelEvidence.model_validate_json(output.read_text(encoding="utf-8"))
            parsed[evidence.model.model_id] = evidence
            validated.append(
                (
                    output.name,
                    output.read_bytes(),
                    {
                        "evidence_id": evidence.evidence_id,
                        "model_id": evidence.model.model_id,
                        "status": evidence.status,
                        "fallback_to_baseline": (
                            evidence.model.model_id != run.baseline_model_id
                            and evidence.status != "accepted"
                        ),
                    },
                )
            )
        baseline = parsed.get(run.baseline_model_id)
        if baseline is None or (
            run.purpose in {"shadow", "production"} and baseline.status != "accepted"
        ):
            raise GovernanceError(
                f"{run.purpose} run has no accepted champion evidence for {run.baseline_model_id}"
            )
        return validated


async def process_predictive(run: ModelRun, identity: str) -> dict:
    async with SessionLocal() as session:
        await assert_run_owned(session, run, identity)
        existing = await existing_artifact_summary(session, run, "predictive")
        await session.commit()
    if existing is not None:
        async with SessionLocal() as session:
            await assert_run_owned(session, run, identity)
            await finish_run(
                session,
                "predictive",
                run.id,
                identity,
                status="succeeded",
                summary=existing,
            )
        return existing
    validated = await asyncio.to_thread(compute_predictive, run)
    async with SessionLocal() as session:
        current = await assert_run_owned(session, run, identity)
        artifacts = []
        for filename, payload, metadata in validated:
            artifact = await persist_artifact(
                session,
                run=current,
                run_type="predictive",
                evidence_type="model_evidence",
                filename=filename,
                payload=payload,
                metadata=metadata,
            )
            artifacts.append({"id": artifact.id, **metadata})
        summary = {"artifacts": artifacts, "models_evaluated": len(artifacts)}
        # Evidence rows and the succeeded transition share one transaction. The
        # row lock serializes this commit against rollback, so a cancelled run
        # can never publish an Agent-consumable artifact.
        await finish_run(
            session,
            "predictive",
            run.id,
            identity,
            status="succeeded",
            summary=summary,
        )
    return summary


def compute_causal(run: CausalRun) -> tuple[bytes, dict]:
    catalog = GovernanceCatalog.default()
    assert_policy_is_current(run, catalog)
    catalog.validate_installed_profile(run.worker_profile)
    contract = resolve_governed_file(Path(settings.model_contract_root), run.contract_key, run.contract_sha256)
    with tempfile.TemporaryDirectory(prefix=f"dvi-causal-{run.id}-") as directory:
        output = Path(directory) / "causal_evidence.json"
        command = [
            sys.executable,
            str(REPO_ROOT / "scripts/run_causal_evaluation.py"),
            str(contract),
            "--output",
            str(output),
            "--environment-lock",
            str(LOCKS[run.worker_profile]),
            "--seed",
            str(run.seed),
        ]
        _run_isolated(command, "causal")
        evidence = CausalEvidence.model_validate_json(output.read_text(encoding="utf-8"))
        if run.purpose in {"shadow", "production"} and evidence.status != "accepted":
            raise GovernanceError(f"{run.purpose} causal run produced non-accepted evidence")
        return output.read_bytes(), {
            "evidence_id": evidence.evidence_id,
            "status": evidence.status,
            "gate": evidence.gate.status,
        }


def _run_isolated(command: list[str], label: str) -> None:
    environment = dict(os.environ)
    environment.update(
        {
            "HF_HUB_OFFLINE": "1",
            "TRANSFORMERS_OFFLINE": "1",
            "PYTHONPATH": str(REPO_ROOT / "backend"),
            "PYTHONWARNINGS": "ignore",
        }
    )
    try:
        result = subprocess.run(
            command,
            cwd=REPO_ROOT,
            env=environment,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=settings.model_job_timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise GovernanceError(
            f"{label} model subprocess exceeded {settings.model_job_timeout_seconds} seconds"
        ) from exc
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "no child-process output")[-4_000:]
        raise GovernanceError(f"{label} model subprocess failed: {detail}")


async def process_causal(run: CausalRun, identity: str) -> dict:
    async with SessionLocal() as session:
        await assert_run_owned(session, run, identity)
        existing = await existing_artifact_summary(session, run, "causal")
        await session.commit()
    if existing is not None:
        async with SessionLocal() as session:
            await assert_run_owned(session, run, identity)
            await finish_run(
                session,
                "causal",
                run.id,
                identity,
                status="succeeded",
                summary=existing,
            )
        return existing
    payload, metadata = await asyncio.to_thread(compute_causal, run)
    async with SessionLocal() as session:
        current = await assert_run_owned(session, run, identity)
        artifact = await persist_artifact(
            session,
            run=current,
            run_type="causal",
            evidence_type="causal_evidence",
            filename="causal_evidence.json",
            payload=payload,
            metadata=metadata,
        )
        summary = {
            "artifacts": [{"id": artifact.id, "status": metadata["status"]}],
            "gate": metadata["gate"],
        }
        await finish_run(
            session,
            "causal",
            run.id,
            identity,
            status="succeeded",
            summary=summary,
        )
    return summary


async def heartbeat_loop(kind: str, run_id: str, identity: str, stop: asyncio.Event) -> None:
    interval = max(10.0, min(30.0, settings.model_worker_stale_seconds / 3))
    while True:
        try:
            await asyncio.wait_for(stop.wait(), timeout=interval)
            return
        except TimeoutError:
            async with SessionLocal() as session:
                if not await heartbeat_run(session, kind, run_id, identity):
                    logger.warning("model_worker_heartbeat_rejected kind=%s run_id=%s", kind, run_id)
                    return


async def process_one(kind: str, identity: str, profile: str) -> bool:
    async with SessionLocal() as session:
        await requeue_stale_runs(
            session,
            kind,
            stale_seconds=settings.model_worker_stale_seconds,
            max_attempts=settings.model_job_max_attempts,
        )
        run = await claim_next_run(session, kind, identity, profile)
    if run is None:
        return False
    stop_heartbeat = asyncio.Event()
    heartbeat = asyncio.create_task(heartbeat_loop(kind, run.id, identity, stop_heartbeat))
    try:
        summary = await (
            process_predictive(run, identity)
            if kind == "predictive"
            else process_causal(run, identity)
        )
    except Exception as exc:
        async with SessionLocal() as session:
            await finish_run(
                session,
                kind,
                run.id,
                identity,
                status="failed",
                error_code=type(exc).__name__.upper(),
                error_message=str(exc),
            )
        logger.exception("model_worker_run_failed kind=%s run_id=%s", kind, run.id)
    else:
        logger.info("model_worker_run_succeeded kind=%s run_id=%s", kind, run.id)
    finally:
        stop_heartbeat.set()
        await heartbeat
    return True


async def run_worker(kind: str, profile: str, *, once: bool = False) -> None:
    allowed_profiles = {
        "predictive": {
            "predictive_champion_py311",
            "tabular_eval_py311",
            "tabular_gpu_eval_py311",
        },
        "causal": {"causal_eval_py311"},
    }
    if profile not in allowed_profiles[kind]:
        raise GovernanceError(f"worker profile {profile} is invalid for kind={kind}")
    enabled = {
        "predictive_champion_py311": (
            settings.model_capabilities_enabled and settings.predictive_champion_enabled
        ),
        "tabular_eval_py311": (
            settings.model_capabilities_enabled and settings.tabular_challenger_enabled
        ),
        "tabular_gpu_eval_py311": (
            settings.model_capabilities_enabled and settings.tabular_challenger_enabled
        ),
        "causal_eval_py311": settings.causal_capabilities_enabled,
    }
    if not enabled[profile]:
        raise GovernanceError(f"worker profile {profile} is disabled by feature flags")
    GovernanceCatalog.default().validate_installed_profile(profile)
    identity = worker_id(kind)
    while True:
        processed = await process_one(kind, identity, profile)
        if once:
            return
        if not processed:
            await asyncio.sleep(settings.model_worker_poll_seconds)
