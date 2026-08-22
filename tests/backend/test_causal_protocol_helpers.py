import pytest

from app.modeling.causal import relative_change
from app.modeling.contracts import CausalStudyContract


def valid_contract() -> dict:
    return {
        "study_id": "valid",
        "snapshot_uri": "snapshot.csv",
        "snapshot_sha256": "a" * 64,
        "row_count": 500,
        "question": {
            "unit": "entity",
            "treatment": "treatment",
            "outcome": "outcome",
            "estimand": "ATE",
            "time_order": "treatment then outcome",
        },
        "confounders": ["age"],
        "effect_modifiers": [],
        "dag": "digraph {age -> treatment; age -> outcome; treatment -> outcome;}",
        "dag_revision": "v1",
        "temporal_order_confirmed": True,
        "privacy_class": "internal",
        "retention_until": "2027-08-13T00:00:00Z",
        "owner": "owner",
        "approved_at": "2026-08-13T00:00:00Z",
    }


def test_relative_change_is_scale_aware() -> None:
    assert relative_change(0.2, 0.22) == pytest.approx(0.1)


def test_causal_contract_rejects_confounder_effect_modifier_overlap() -> None:
    with pytest.raises(ValueError, match="unique and disjoint"):
        CausalStudyContract.model_validate(
            {
                "study_id": "invalid",
                "snapshot_uri": "snapshot.csv",
                "snapshot_sha256": "a" * 64,
                "row_count": 500,
                "question": {
                    "unit": "entity",
                    "treatment": "treatment",
                    "outcome": "outcome",
                    "estimand": "ATE",
                    "time_order": "treatment then outcome",
                },
                "confounders": ["age"],
                "effect_modifiers": ["age"],
                "dag": "digraph {treatment -> outcome;}",
                "dag_revision": "v1",
                "temporal_order_confirmed": True,
                "privacy_class": "internal",
                "retention_until": "2027-08-13T00:00:00Z",
                "owner": "owner",
                "approved_at": "2026-08-13T00:00:00Z",
            }
        )


def test_econml_is_only_enabled_by_explicit_heterogeneity_strategy() -> None:
    assert CausalStudyContract.model_validate(valid_contract()).estimator_strategy == "dowhy_only"
    payload = valid_contract()
    payload["estimator_strategy"] = "dowhy_econml"
    with pytest.raises(ValueError, match="effect modifier"):
        CausalStudyContract.model_validate(payload)
