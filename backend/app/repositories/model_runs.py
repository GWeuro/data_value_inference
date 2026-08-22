from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Literal

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.evidence import CausalRun, ModelRun


RunKind = Literal["predictive", "causal"]


def run_model(kind: RunKind):
    return ModelRun if kind == "predictive" else CausalRun


async def claim_next_run(
    session: AsyncSession,
    kind: RunKind,
    worker_id: str,
    worker_profile: str | None = None,
):
    model = run_model(kind)
    now = datetime.now(UTC)
    statement = (
        select(model)
        .where(model.status == "queued", model.available_at <= now)
        .order_by(model.created_at, model.id)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    if worker_profile is not None:
        statement = statement.where(model.worker_profile == worker_profile)
    run = (await session.execute(statement)).scalars().first()
    if run is None:
        return None
    run.status = "running"
    run.worker_id = worker_id
    run.started_at = run.started_at or now
    run.heartbeat_at = now
    run.attempts += 1
    await session.commit()
    return run


async def finish_run(
    session: AsyncSession,
    kind: RunKind,
    run_id: str,
    worker_id: str,
    *,
    status: Literal["succeeded", "failed"],
    summary: dict | None = None,
    error_code: str | None = None,
    error_message: str | None = None,
) -> None:
    model = run_model(kind)
    run = await session.get(model, run_id, with_for_update=True)
    if run is None or run.status != "running" or run.worker_id != worker_id:
        return
    run.status = status
    run.finished_at = datetime.now(UTC)
    run.heartbeat_at = run.finished_at
    run.result_summary_json = summary or {}
    run.error_code = error_code
    run.error_message = (error_message or "")[:4_000] or None
    await session.commit()


async def heartbeat_run(session: AsyncSession, kind: RunKind, run_id: str, worker_id: str) -> bool:
    model = run_model(kind)
    result = await session.execute(
        update(model)
        .where(model.id == run_id, model.status == "running", model.worker_id == worker_id)
        .values(heartbeat_at=datetime.now(UTC))
    )
    await session.commit()
    return bool(result.rowcount)


async def requeue_stale_runs(session: AsyncSession, kind: RunKind, *, stale_seconds: int, max_attempts: int) -> int:
    model = run_model(kind)
    now = datetime.now(UTC)
    cutoff = now - timedelta(seconds=stale_seconds)
    retry = await session.execute(
        update(model)
        .where(model.status == "running", model.heartbeat_at < cutoff, model.attempts < max_attempts)
        .values(status="queued", worker_id=None, available_at=now, error_code="STALE_WORKER_RETRY")
    )
    await session.execute(
        update(model)
        .where(model.status == "running", model.heartbeat_at < cutoff, model.attempts >= max_attempts)
        .values(status="failed", finished_at=now, error_code="STALE_WORKER_EXHAUSTED", error_message="Worker heartbeat expired")
    )
    await session.commit()
    return int(retry.rowcount or 0)
