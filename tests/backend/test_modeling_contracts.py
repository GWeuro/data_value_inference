from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.modeling.contracts import (
    AttributionEvidence,
    CapabilityStatus,
    CausalDiagnostics,
    CausalEvidence,
    CausalEstimate,
    CausalIdentification,
    CausalProvenance,
    CausalQuestion,
    DatasetContract,
    EvidenceDataset,
    EvaluationThresholds,
    FeatureContract,
    GateEvidence,
    GovernanceRef,
    HumanReviewEvidence,
    MetricValue,
    ModelComparison,
    ModelEvidence,
    ModelIdentity,
    ModelMetrics,
    PrivacyClass,
    ProvenanceEvidence,
    RuntimeEvidence,
    SplitContract,
    SplitStrategy,
    TargetContract,
    TaskType,
    assert_causal_language_allowed,
)


HASH = "a" * 64


def target() -> TargetContract:
    return TargetContract(
        name="outcome",
        task_type=TaskType.binary_classification,
        definition="Whether the event occurred.",
        observation_window="30d",
        prediction_horizon="7d",
    )


def test_dataset_contract_rejects_target_leakage() -> None:
    with pytest.raises(ValidationError, match="target cannot be included"):
        DatasetContract(
            dataset_id="events-v1",
            snapshot_uri="file:///approved/events.csv",
            snapshot_sha256=HASH,
            row_unit="event",
            row_count=100,
            target=target(),
            features=FeatureContract(allowed=["feature_a", "outcome"]),
            split=SplitContract(strategy=SplitStrategy.stratified, key="entity_id"),
            thresholds=EvaluationThresholds(
                primary_metric="roc_auc",
                minimum_detectable_effect=0.01,
                noninferiority_margin=0.01,
            ),
            privacy_class=PrivacyClass.confidential,
            retention_until=datetime(2027, 8, 13, tzinfo=UTC),
            owner="product-owner",
            approved_at=datetime.now(UTC),
        )


def test_accepted_model_evidence_requires_governance_and_complete_metrics() -> None:
    common = dict(
        evidence_id="mev-1",
        governance=GovernanceRef(
            policy_revision="policy-v1",
            capability_status=CapabilityStatus.license_allowed,
            approval_id="license-review-1",
        ),
        task=target(),
        dataset=EvidenceDataset(
            snapshot_hash=HASH,
            row_count=100,
            feature_count=1,
            split_strategy=SplitStrategy.stratified,
            test_window="seeded holdout",
        ),
        model=ModelIdentity(
            model_id="xgboost-cpu",
            provider="xgboost",
            package_version="3.1.3",
            source_commit="2ac59440",
            config_hash=HASH,
        ),
        provenance=ProvenanceEvidence(
            code_commit="abcdef1",
            environment_lock_hash=HASH,
            evaluation_protocol_hash=HASH,
            random_seeds=[11, 23],
        ),
    )
    with pytest.raises(ValidationError, match="requires metrics"):
        ModelEvidence(status="accepted", **common)

    common["governance"] = GovernanceRef(
        policy_revision="policy-v1",
        capability_status=CapabilityStatus.evaluation_approved,
        approval_id="eval-review-1",
    )
    evidence = ModelEvidence(
        status="accepted",
        metrics=ModelMetrics(primary=MetricValue(name="roc_auc", value=0.8, ci95=(0.7, 0.9))),
        comparison=ModelComparison(
            baseline_model_id="dummy-classifier",
            metric_delta=0.1,
            delta_ci95=(0.05, 0.15),
            noninferiority_pass=True,
            improvement_pass=True,
        ),
        attributions=AttributionEvidence(
            method="tree_shap",
            background_definition="training fold",
        ),
        runtime=RuntimeEvidence(device="cpu", p95_latency_ms=15, peak_memory_mb=100),
        **common,
    )
    assert evidence.causal_claim_allowed is False
    assert evidence.attributions and evidence.attributions.causal_interpretation_allowed is False


def test_causal_language_is_fail_closed_until_review_and_gate_pass() -> None:
    evidence = CausalEvidence(
        evidence_id="cev-1",
        status="accepted",
        governance=GovernanceRef(
            policy_revision="policy-v1",
            capability_status=CapabilityStatus.production_approved,
            approval_id="eval-review-1",
        ),
        question=CausalQuestion(
            unit="customer",
            treatment="offer",
            outcome="conversion",
            estimand="ATE",
            time_order="offer precedes conversion",
        ),
        identification=CausalIdentification(
            dag_revision="dag-v1",
            strategy="backdoor",
            adjustment_set=["age"],
            assumptions=["exchangeability", "positivity", "consistency"],
            identified=True,
        ),
        estimate=CausalEstimate(
            method="backdoor.linear_regression",
            value=0.1,
            unit="probability points",
            interval=(0.05, 0.15),
            sample_size=1000,
        ),
        diagnostics=CausalDiagnostics(
            overlap={"minimum_propensity": 0.1},
            refutations=[{"method": "placebo", "passed": True}, {"method": "subset", "passed": True}],
            sensitivity={"robustness_value": 0.2},
        ),
        provenance=CausalProvenance(
            dataset_snapshot_hash=HASH,
            code_commit="abcdef1",
            environment_lock_hash=HASH,
            dowhy_version="0.14",
            random_seed=42,
        ),
        human_review=HumanReviewEvidence(status="pending"),
        gate=GateEvidence(gate_id="GATE-03", status="pending"),
    )
    with pytest.raises(ValueError, match="causal wording requires"):
        assert_causal_language_allowed(evidence)

    confirmed = evidence.model_copy(
        update={
            "human_review": HumanReviewEvidence(
                status="confirmed", review_id="review-1", version_valid=True
            ),
            "gate": GateEvidence(
                gate_id="GATE-03",
                status="passed",
                snapshot_sha256=HASH,
                source_id="simulation-1",
            ),
        }
    )
    assert_causal_language_allowed(confirmed)
