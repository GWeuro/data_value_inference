import pytest
from pydantic import ValidationError

from app.core.errors import APIError
from app.services.agent_evidence import ensure_agent_output_is_causal_safe, prepare_agent_evidence


def test_agent_rejects_causal_wording_without_approved_causal_evidence() -> None:
    with pytest.raises(APIError) as exc:
        ensure_agent_output_is_causal_safe({"summary": "该字段会导致结果上升"}, [])
    assert exc.value.detail["error"]["code"] == "UNAPPROVED_CAUSAL_CLAIM"


def test_agent_allows_predictive_language_without_causal_evidence() -> None:
    ensure_agent_output_is_causal_safe({"summary": "该字段与结果存在预测相关性"}, [])


def test_rejected_model_evidence_is_not_forwarded_to_agent() -> None:
    # Invalid/incomplete payloads still fail validation instead of being silently forwarded.
    with pytest.raises(ValidationError):
        prepare_agent_evidence([{"status": "rejected"}], [])


def approved_causal_evidence() -> dict:
    return {
        "evidence_id": "cev-approved-1",
        "status": "accepted",
        "governance": {
            "policy_revision": "policy-v1",
            "capability_status": "production_approved",
            "approval_id": "approval-1",
        },
        "question": {
            "unit": "customer",
            "treatment": "offer",
            "outcome": "conversion",
            "estimand": "ATE",
            "time_order": "offer precedes conversion",
        },
        "identification": {
            "dag_revision": "dag-v1",
            "strategy": "backdoor",
            "adjustment_set": ["age"],
            "assumptions": ["exchangeability"],
            "identified": True,
        },
        "estimate": {
            "method": "linear",
            "value": 0.1,
            "unit": "probability points",
            "interval": [0.05, 0.15],
            "sample_size": 1000,
        },
        "diagnostics": {
            "overlap": {"passed": True},
            "refutations": [{"method": "placebo"}, {"method": "subset"}],
            "sensitivity": {"passed": True},
        },
        "provenance": {
            "dataset_snapshot_hash": "a" * 64,
            "code_commit": "abcdef1",
            "environment_lock_hash": "b" * 64,
            "dowhy_version": "0.14",
            "random_seed": 42,
        },
        "human_review": {"status": "confirmed", "review_id": "review-1", "version_valid": True},
        "gate": {
            "gate_id": "GATE-03",
            "status": "passed",
            "snapshot_sha256": "c" * 64,
            "source_id": "simulation-1",
        },
    }


def test_approved_evidence_only_authorizes_its_named_relation() -> None:
    evidence = approved_causal_evidence()
    ensure_agent_output_is_causal_safe(
        {"summary": "依据 cev-approved-1，offer 对 conversion 的因果效应受既定假设限制"},
        [evidence],
    )
    with pytest.raises(APIError, match="treatment/outcome"):
        ensure_agent_output_is_causal_safe(
            {"evidence_id": "cev-approved-1", "summary": "price 会导致 churn"},
            [evidence],
        )


def test_evidence_id_must_be_attached_to_each_causal_claim() -> None:
    evidence = approved_causal_evidence()
    with pytest.raises(APIError, match="treatment/outcome"):
        ensure_agent_output_is_causal_safe(
            {
                "evidence_id": "cev-approved-1",
                "summary": "offer 对 conversion 的因果效应受既定假设限制",
            },
            [evidence],
        )
