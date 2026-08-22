from io import BytesIO
from pathlib import Path

import pytest

from app.modeling.governance import GovernanceCatalog, GovernanceError
from scripts.promote_model_artifact import promote_artifact


def catalog_for_payload(tmp_path: Path, payload: bytes) -> GovernanceCatalog:
    tmp_path.mkdir(parents=True)
    digest = __import__("hashlib").sha256(payload).hexdigest()
    revision = "test-policy"
    (tmp_path / "allowlist.yml").write_text(
        f"policy_revision: {revision}\napproved_licenses: [MIT]\npackages: []\nprofiles: {{}}\n",
        encoding="utf-8",
    )
    (tmp_path / "blocked.yml").write_text(f"policy_revision: {revision}\nmodels: []\n", encoding="utf-8")
    (tmp_path / "capability_matrix.yml").write_text(
        f"policy_revision: {revision}\nmodels: []\n", encoding="utf-8"
    )
    (tmp_path / "transitive_license_policy.yml").write_text(
        f"policy_revision: {revision}\nprofile_findings: {{}}\n", encoding="utf-8"
    )
    (tmp_path / "artifacts.yml").write_text(
        "\n".join(
            [
                f"policy_revision: {revision}",
                "artifacts:",
                "  - artifact_id: fixture",
                "    filename: fixture.bin",
                "    source_url: https://models.invalid/fixture.bin",
                "    source_revision: abcdef1",
                f"    sha256: {digest}",
                f"    size_bytes: {len(payload)}",
                "    weight_license: MIT",
                "    status: license_allowed",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return GovernanceCatalog(tmp_path)


def test_promote_artifact_verifies_and_writes_receipt_atomically(tmp_path: Path) -> None:
    payload = b"approved-model"
    catalog = catalog_for_payload(tmp_path / "catalog", payload)
    root = tmp_path / "artifacts"

    destination, receipt = promote_artifact(
        "fixture", root, catalog=catalog, opener=lambda *_args, **_kwargs: BytesIO(payload)
    )

    assert destination.read_bytes() == payload
    assert receipt.is_file()
    assert "test-policy" in receipt.read_text(encoding="utf-8")


def test_promote_artifact_removes_partial_file_on_failed_verification(tmp_path: Path) -> None:
    catalog = catalog_for_payload(tmp_path / "catalog", b"approved-model")
    root = tmp_path / "artifacts"

    with pytest.raises(GovernanceError, match="size mismatch"):
        promote_artifact(
            "fixture", root, catalog=catalog, opener=lambda *_args, **_kwargs: BytesIO(b"bad")
        )

    assert not (root / "fixture.bin").exists()
    assert not list(root.glob(".fixture.bin.*"))


def test_preexisting_verified_artifact_recreates_and_then_validates_receipt(tmp_path: Path) -> None:
    payload = b"approved-model"
    catalog = catalog_for_payload(tmp_path / "catalog", payload)
    root = tmp_path / "artifacts"
    root.mkdir()
    destination = root / "fixture.bin"
    destination.write_bytes(payload)

    _, receipt = promote_artifact(
        "fixture", root, catalog=catalog, opener=lambda *_args, **_kwargs: BytesIO(b"unused")
    )
    assert receipt.is_file()

    receipt.write_text('{"artifact_id": "wrong"}\n', encoding="utf-8")
    with pytest.raises(GovernanceError, match="receipt does not match"):
        promote_artifact(
            "fixture", root, catalog=catalog, opener=lambda *_args, **_kwargs: BytesIO(b"unused")
        )


def test_blocked_artifact_is_rejected_before_network_access(tmp_path: Path) -> None:
    network_accessed = False

    def opener(*_args, **_kwargs):
        nonlocal network_accessed
        network_accessed = True
        return BytesIO(b"unused")

    with pytest.raises(GovernanceError, match="artifact is blocked"):
        promote_artifact(
            "tabdpt-v1-2",
            tmp_path,
            catalog=GovernanceCatalog.default(),
            opener=opener,
        )
    assert network_accessed is False
