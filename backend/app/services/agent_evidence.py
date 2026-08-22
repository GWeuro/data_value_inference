from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import settings
from ..core.errors import APIError
from ..modeling.contracts import CAPABILITY_ORDER, CapabilityStatus, CausalEvidence, ModelEvidence
from ..modeling.governance import GovernanceCatalog, GovernanceError
from ..models.evidence import CausalRun, EvidenceArtifact, ModelRun
from .evidence_store import read_verified_evidence


CAUSAL_CLAIM_PATTERN = re.compile(
    r"(?:因果(?:关系|效应|影响|结论)?|导致|造成|引发|\bcaus(?:e|es|ed|al|ality)\b)",
    flags=re.IGNORECASE,
)


def prepare_agent_evidence(
    model_payloads: list[dict[str, Any]],
    causal_payloads: list[dict[str, Any]],
    *,
    minimum_model_status: CapabilityStatus = CapabilityStatus.production_approved,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    model_context = []
    for payload in model_payloads:
        evidence = ModelEvidence.model_validate(payload)
        if (
            evidence.status != "accepted"
            or CAPABILITY_ORDER[evidence.governance.capability_status]
            < CAPABILITY_ORDER[minimum_model_status]
        ):
            continue
        item = evidence.model_dump(mode="json")
        item["interpretation"] = "predictive_association_only"
        item["causal_language_allowed"] = False
        model_context.append(item)
    causal_context = []
    for payload in causal_payloads:
        evidence = CausalEvidence.model_validate(payload)
        if (
            not evidence.causal_language_allowed
            or evidence.governance.capability_status != CapabilityStatus.production_approved
        ):
            continue
        item = evidence.model_dump(mode="json")
        item["causal_language_allowed"] = evidence.causal_language_allowed
        causal_context.append(item)
    return model_context, causal_context


async def load_project_agent_evidence(
    session: AsyncSession, project_id: str
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    catalog = GovernanceCatalog.default()
    catalog_fingerprint = catalog.source_fingerprint()
    artifacts = (
        await session.execute(
            select(EvidenceArtifact)
            .where(
                EvidenceArtifact.project_id == project_id,
                EvidenceArtifact.policy_revision == catalog.policy_revision,
                EvidenceArtifact.retention_until > datetime.now(UTC),
            )
            .order_by(EvidenceArtifact.created_at)
        )
    ).scalars().all()
    predictive_source_ids = {
        artifact.source_run_id
        for artifact in artifacts
        if artifact.source_run_type == "predictive"
    }
    causal_source_ids = {
        artifact.source_run_id
        for artifact in artifacts
        if artifact.source_run_type in {"causal", "causal_confirmation"}
    }
    successful_predictive_ids = set()
    if predictive_source_ids:
        successful_predictive_ids = set(
            (
                await session.execute(
                    select(ModelRun.id).where(
                        ModelRun.id.in_(predictive_source_ids),
                        ModelRun.status == "succeeded",
                        ModelRun.purpose == "production",
                        ModelRun.governance_revision == catalog.policy_revision,
                        ModelRun.governance_sha256 == catalog_fingerprint,
                    )
                )
            ).scalars()
        )
    successful_causal_ids = set()
    if causal_source_ids:
        successful_causal_ids = set(
            (
                await session.execute(
                    select(CausalRun.id).where(
                        CausalRun.id.in_(causal_source_ids),
                        CausalRun.status == "succeeded",
                        CausalRun.purpose == "production",
                        CausalRun.governance_revision == catalog.policy_revision,
                        CausalRun.governance_sha256 == catalog_fingerprint,
                    )
                )
            ).scalars()
        )
    model_payloads: list[dict[str, Any]] = []
    causal_payloads: list[dict[str, Any]] = []
    try:
        for artifact in artifacts:
            source_is_consumable = (
                artifact.source_run_type == "predictive"
                and artifact.source_run_id in successful_predictive_ids
            ) or (
                artifact.source_run_type in {"causal", "causal_confirmation"}
                and artifact.source_run_id in successful_causal_ids
            )
            if not source_is_consumable:
                continue
            raw = read_verified_evidence(
                Path(settings.model_evidence_root), artifact.storage_uri, artifact.sha256
            )
            payload = json.loads(raw)
            if payload.get("evidence_id") != artifact.evidence_id:
                raise GovernanceError("database evidence_id does not match immutable artifact")
            if artifact.evidence_type == "model_evidence":
                model_payloads.append(payload)
            elif artifact.evidence_type == "causal_evidence":
                causal_payloads.append(payload)
    except (GovernanceError, json.JSONDecodeError, ValueError) as exc:
        raise APIError(
            "MODEL_EVIDENCE_INVALID",
            "结构化模型证据校验失败，已停止向 Agent 提供证据",
            http_status=422,
            details={"reason": str(exc)},
        ) from exc
    return prepare_agent_evidence(model_payloads, causal_payloads)


def ensure_agent_output_is_causal_safe(payload: Any, causal_payloads: list[dict[str, Any]]) -> None:
    approved: list[CausalEvidence] = []
    for item in causal_payloads:
        evidence = CausalEvidence.model_validate(item)
        if (
            evidence.causal_language_allowed
            and evidence.governance.capability_status == CapabilityStatus.production_approved
        ):
            approved.append(evidence)
    strings: list[str] = []

    def collect(value: Any) -> None:
        if isinstance(value, str):
            strings.append(value)
        elif isinstance(value, dict):
            for child in value.values():
                collect(child)
        elif isinstance(value, list):
            for child in value:
                collect(child)

    collect(payload)
    claims = [value for value in strings if CAUSAL_CLAIM_PATTERN.search(value)]
    if not claims:
        return
    for claim in claims:
        normalized = claim.lower()
        matched = any(
            evidence.evidence_id.lower() in normalized
            and evidence.question.treatment.lower() in normalized
            and evidence.question.outcome.lower() in normalized
            for evidence in approved
        )
        if not matched:
            raise APIError(
                "UNAPPROVED_CAUSAL_CLAIM",
                "因果措辞必须同时引用已确认证据 ID 及其 treatment/outcome",
                http_status=422,
            )
