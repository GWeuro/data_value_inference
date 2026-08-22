from pathlib import Path

import pytest

from app.modeling.contracts import CapabilityStatus
from app.modeling.governance import GovernanceCatalog, GovernanceError


class Distribution:
    def __init__(self, name: str, version: str):
        self.metadata = {"Name": name}
        self.version = version


def test_default_governance_catalog_is_consistent_and_blocks_disallowed_models() -> None:
    catalog = GovernanceCatalog.default()
    assert catalog.policy_revision == "dvi-model-policy-2026-08-13-v1"
    assert len(catalog.source_fingerprint()) == 64
    assert catalog.model("xgboost-cpu")["status"] == "blocked"
    with pytest.raises(GovernanceError, match="model is blocked"):
        catalog.model("limix")
    with pytest.raises(GovernanceError, match="requires evaluation_approved"):
        catalog.require_model_status("tabicl-v2-classifier", CapabilityStatus.evaluation_approved)


def test_profile_validation_checks_exact_direct_versions() -> None:
    catalog = GovernanceCatalog.default()
    direct = catalog.allowlist["profiles"]["predictive_champion_py311"]["direct"]
    catalog.validate_installed_profile(
        "predictive_champion_py311",
        distributions=[Distribution(name, version) for name, version in direct.items()],
        allow_blocked_for_audit=True,
    )
    mismatched = dict(direct)
    mismatched["scikit-learn"] = "1.7.1"
    with pytest.raises(GovernanceError, match="runtime profile mismatch"):
        catalog.validate_installed_profile(
            "predictive_champion_py311",
            distributions=[Distribution(name, version) for name, version in mismatched.items()],
            allow_blocked_for_audit=True,
        )


def test_blocked_profile_cannot_be_used_as_a_runtime() -> None:
    catalog = GovernanceCatalog.default()
    direct = catalog.allowlist["profiles"]["tabular_eval_py311"]["direct"]
    with pytest.raises(GovernanceError, match="runtime profile .* is blocked"):
        catalog.validate_installed_profile(
            "tabular_eval_py311",
            distributions=[Distribution(name, version) for name, version in direct.items()],
        )

    # Audit tooling can still inventory the isolated environment without authorizing execution.
    catalog.validate_installed_profile(
        "tabular_eval_py311",
        distributions=[Distribution(name, version) for name, version in direct.items()],
        allow_blocked_for_audit=True,
    )


def test_artifact_verification_fails_closed_on_size_or_hash_mismatch(tmp_path: Path) -> None:
    catalog = GovernanceCatalog.default()
    path = tmp_path / "tabdpt1_2.safetensors"
    path.write_bytes(b"not-the-model")
    with pytest.raises(GovernanceError, match="requires license_allowed"):
        catalog.verify_artifact("tabdpt-v1-2", path, CapabilityStatus.license_allowed)


def test_governed_artifact_catalog_includes_tabdpt_cross_check_weight() -> None:
    artifact = GovernanceCatalog.default().artifact("tabdpt-v1-1")
    assert artifact.filename == "tabdpt1_1.safetensors"
    assert artifact.sha256 == "4ec5d9e94e2502d21bfcf68b3a9a0b73d5520181f58f57712b1f710efedb28c7"
    assert artifact.size_bytes == 307497212
    assert artifact.capability_status is CapabilityStatus.blocked


def test_all_runtime_profiles_are_blocked_under_strict_policy() -> None:
    catalog = GovernanceCatalog.default()
    for profile in catalog.allowlist["profiles"]:
        assert catalog.allowlist["profiles"][profile]["status"] == "blocked"
    for model in catalog.capability_matrix["models"]:
        assert model["status"] == "blocked"
