from __future__ import annotations

import hashlib
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path
from typing import Any, Iterable

import yaml

from .contracts import CAPABILITY_ORDER, CapabilityStatus


class GovernanceError(RuntimeError):
    """Raised when capability governance must fail closed."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise GovernanceError(f"governance file is missing: {path}")
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise GovernanceError(f"governance file must contain a mapping: {path}")
    return payload


@dataclass(frozen=True)
class ArtifactRecord:
    artifact_id: str
    filename: str
    sha256: str
    size_bytes: int
    source_url: str
    source_revision: str
    weight_license: str
    capability_status: CapabilityStatus


class GovernanceCatalog:
    REQUIRED_FILES = (
        "allowlist.yml",
        "blocked.yml",
        "artifacts.yml",
        "capability_matrix.yml",
        "transitive_license_policy.yml",
    )

    def __init__(self, root: Path):
        self.root = root.resolve()
        self.allowlist = _load_yaml(self.root / "allowlist.yml")
        self.blocked = _load_yaml(self.root / "blocked.yml")
        self.artifacts = _load_yaml(self.root / "artifacts.yml")
        self.capability_matrix = _load_yaml(self.root / "capability_matrix.yml")
        self.transitive_license_policy = _load_yaml(self.root / "transitive_license_policy.yml")
        self.validate_catalog()

    @classmethod
    def default(cls) -> "GovernanceCatalog":
        return cls(Path(__file__).resolve().parents[1] / "resources" / "model_governance")

    @property
    def policy_revision(self) -> str:
        return str(self.allowlist["policy_revision"])

    def validate_catalog(self) -> None:
        revisions = {
            str(payload.get("policy_revision") or "")
            for payload in (
                self.allowlist,
                self.blocked,
                self.artifacts,
                self.capability_matrix,
                self.transitive_license_policy,
            )
        }
        if len(revisions) != 1 or not next(iter(revisions), ""):
            raise GovernanceError("all governance files must use one non-empty policy_revision")

        approved_licenses = set(self.allowlist.get("approved_licenses") or [])
        if not approved_licenses:
            raise GovernanceError("approved_licenses cannot be empty")

        package_ids: set[str] = set()
        package_versions: dict[str, set[str]] = {}
        package_statuses: dict[str, CapabilityStatus] = {}
        for item in self.allowlist.get("packages") or []:
            package_id = str(item.get("package_id") or "")
            if not package_id or package_id in package_ids:
                raise GovernanceError(f"package_id is missing or duplicated: {package_id!r}")
            package_ids.add(package_id)
            if item.get("license") not in approved_licenses:
                raise GovernanceError(f"package {package_id} has an unapproved license")
            package_status = self._status(item.get("status"))
            self._require_approval_metadata(item, package_status, f"package {package_id}")
            package_statuses[package_id] = package_status
            versions = {str(item.get("version") or "")}
            versions.update(str(version) for version in (item.get("allowed_versions") or {}))
            if "" in versions:
                raise GovernanceError(f"package {package_id} has an empty allowed version")
            package_versions[package_id] = versions

        for profile, config in (self.allowlist.get("profiles") or {}).items():
            if not isinstance(config, dict):
                raise GovernanceError(f"profile must be a mapping: {profile}")
            profile_status = self._status(config.get("status"))
            self._require_approval_metadata(config, profile_status, f"profile {profile}")
            findings = (
                self.transitive_license_policy.get("profile_findings") or {}
            ).get(profile)
            if not isinstance(findings, list):
                raise GovernanceError(f"profile {profile} lacks transitive license findings")
            if findings and profile_status != CapabilityStatus.blocked:
                raise GovernanceError(f"profile {profile} has blocked licenses but is not blocked")
            if not findings and profile_status == CapabilityStatus.blocked:
                raise GovernanceError(f"profile {profile} is blocked without a license finding")
            inventory = (
                self.transitive_license_policy.get("profile_license_inventory") or {}
            ).get(profile)
            if profile_status != CapabilityStatus.blocked and not isinstance(inventory, dict):
                raise GovernanceError(f"allowed profile {profile} lacks a full license inventory")
            review = (
                self.transitive_license_policy.get("license_inventory_review") or {}
            ).get(profile)
            if profile_status != CapabilityStatus.blocked and (
                not isinstance(review, dict)
                or not all(review.get(field) for field in ("reviewed_by", "reviewed_at", "evidence_basis"))
            ):
                raise GovernanceError(f"allowed profile {profile} lacks license review metadata")
            for package_id, version in (config.get("direct") or {}).items():
                if package_id not in package_versions:
                    raise GovernanceError(f"profile {profile} references unknown package {package_id}")
                if str(version) not in package_versions[package_id]:
                    raise GovernanceError(
                        f"profile {profile} uses unapproved version {package_id}=={version}"
                    )

        blocked_ids = {str(item.get("model_id") or "") for item in self.blocked.get("models") or []}
        if "" in blocked_ids:
            raise GovernanceError("blocked model_id cannot be empty")

        artifact_ids: set[str] = set()
        artifact_statuses: dict[str, CapabilityStatus] = {}
        for item in self.artifacts.get("artifacts") or []:
            artifact = self._artifact(item)
            if artifact.artifact_id in artifact_ids:
                raise GovernanceError(f"duplicate artifact_id: {artifact.artifact_id}")
            artifact_ids.add(artifact.artifact_id)
            artifact_statuses[artifact.artifact_id] = artifact.capability_status
            if artifact.weight_license not in approved_licenses:
                raise GovernanceError(f"artifact {artifact.artifact_id} has an unapproved license")
            self._require_approval_metadata(
                item, artifact.capability_status, f"artifact {artifact.artifact_id}"
            )

        model_ids: set[str] = set()
        for item in self.capability_matrix.get("models") or []:
            model_id = str(item.get("model_id") or "")
            if not model_id or model_id in model_ids:
                raise GovernanceError(f"model_id is missing or duplicated: {model_id!r}")
            if model_id in blocked_ids:
                raise GovernanceError(f"model cannot be both allowed and blocked: {model_id}")
            model_ids.add(model_id)
            model_status = self._status(item.get("status"))
            self._require_approval_metadata(item, model_status, f"model {model_id}")
            package_id = str(item.get("package_id") or "")
            if package_id not in package_statuses:
                raise GovernanceError(f"model {model_id} references unknown package {package_id}")
            if CAPABILITY_ORDER[package_statuses[package_id]] < CAPABILITY_ORDER[model_status]:
                raise GovernanceError(f"model {model_id} is approved beyond package {package_id}")
            artifact_id = item.get("artifact_id")
            if artifact_id and artifact_id not in artifact_ids:
                raise GovernanceError(f"model {model_id} references unknown artifact {artifact_id}")
            if artifact_id and CAPABILITY_ORDER[artifact_statuses[artifact_id]] < CAPABILITY_ORDER[model_status]:
                raise GovernanceError(f"model {model_id} is approved beyond artifact {artifact_id}")
            if model_status not in {
                CapabilityStatus.license_allowed,
                CapabilityStatus.blocked,
            }:
                bounds = item.get("validated_bounds") or {}
                if any(value == "pending_internal_eval" for value in bounds.values()):
                    raise GovernanceError(f"approved model {model_id} has pending validated_bounds")

    def _status(self, value: Any) -> CapabilityStatus:
        try:
            return CapabilityStatus(str(value))
        except ValueError as exc:
            raise GovernanceError(f"invalid capability status: {value!r}") from exc

    def _require_approval_metadata(
        self, item: dict[str, Any], status: CapabilityStatus, label: str
    ) -> None:
        if status in {CapabilityStatus.license_allowed, CapabilityStatus.blocked}:
            return
        required = ("approval_id", "approved_by", "approved_at", "security_scan_status")
        missing = [name for name in required if not item.get(name)]
        if missing:
            raise GovernanceError(f"{label} is {status.value} but lacks approval metadata: {missing}")
        if item.get("security_scan_status") != "passed":
            raise GovernanceError(f"{label} security scan has not passed")

    def _artifact(self, item: dict[str, Any]) -> ArtifactRecord:
        try:
            sha256 = str(item["sha256"])
            if len(sha256) != 64 or any(ch not in "0123456789abcdef" for ch in sha256):
                raise ValueError("invalid SHA-256")
            return ArtifactRecord(
                artifact_id=str(item["artifact_id"]),
                filename=str(item["filename"]),
                sha256=sha256,
                size_bytes=int(item["size_bytes"]),
                source_url=str(item["source_url"]),
                source_revision=str(item["source_revision"]),
                weight_license=str(item["weight_license"]),
                capability_status=self._status(item["status"]),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise GovernanceError(f"invalid artifact record: {item!r}") from exc

    def artifact(self, artifact_id: str) -> ArtifactRecord:
        for item in self.artifacts.get("artifacts") or []:
            if item.get("artifact_id") == artifact_id:
                return self._artifact(item)
        raise GovernanceError(f"artifact is not approved: {artifact_id}")

    def model(self, model_id: str) -> dict[str, Any]:
        for item in self.blocked.get("models") or []:
            if item.get("model_id") == model_id:
                raise GovernanceError(f"model is blocked: {model_id}: {item.get('reason', '')}")
        for item in self.capability_matrix.get("models") or []:
            if item.get("model_id") == model_id:
                return dict(item)
        raise GovernanceError(f"model is not in the approved capability matrix: {model_id}")

    def require_model_status(self, model_id: str, required: CapabilityStatus) -> dict[str, Any]:
        model = self.model(model_id)
        actual = self._status(model.get("status"))
        if actual == CapabilityStatus.blocked or CAPABILITY_ORDER[actual] < CAPABILITY_ORDER[required]:
            raise GovernanceError(f"model {model_id} is {actual.value}, requires {required.value}")
        return model

    def verify_artifact(self, artifact_id: str, path: Path, required: CapabilityStatus) -> ArtifactRecord:
        artifact = self.artifact(artifact_id)
        if CAPABILITY_ORDER[artifact.capability_status] < CAPABILITY_ORDER[required]:
            raise GovernanceError(
                f"artifact {artifact_id} is {artifact.capability_status.value}, requires {required.value}"
            )
        resolved = path.resolve()
        if not resolved.is_file():
            raise GovernanceError(f"artifact file is missing: {resolved}")
        if resolved.name != artifact.filename:
            raise GovernanceError(f"artifact filename mismatch: {resolved.name} != {artifact.filename}")
        if resolved.stat().st_size != artifact.size_bytes:
            raise GovernanceError(f"artifact size mismatch: {artifact_id}")
        if sha256_file(resolved) != artifact.sha256:
            raise GovernanceError(f"artifact SHA-256 mismatch: {artifact_id}")
        return artifact

    def validate_installed_profile(
        self,
        profile: str,
        distributions: Iterable[metadata.Distribution] | None = None,
        *,
        allow_blocked_for_audit: bool = False,
    ) -> None:
        profiles = self.allowlist.get("profiles") or {}
        expected = profiles.get(profile)
        if not isinstance(expected, dict):
            raise GovernanceError(f"unknown runtime profile: {profile}")
        profile_status = self._status(expected.get("status"))
        if profile_status == CapabilityStatus.blocked and not allow_blocked_for_audit:
            raise GovernanceError(
                f"runtime profile {profile} is blocked: {expected.get('blocked_reason', '')}"
            )
        locked = {str(name).lower().replace("_", "-"): str(version) for name, version in (expected.get("direct") or {}).items()}
        installed = {}
        values = distributions if distributions is not None else metadata.distributions()
        for distribution in values:
            name = str(distribution.metadata.get("Name") or "").lower().replace("_", "-")
            if name in locked:
                installed[name] = distribution.version
        missing = sorted(set(locked) - set(installed))
        mismatched = sorted(name for name, version in installed.items() if version != locked[name])
        if missing or mismatched:
            raise GovernanceError(
                f"runtime profile mismatch; missing={missing}, mismatched={[(name, installed[name], locked[name]) for name in mismatched]}"
            )

    def source_fingerprint(self) -> str:
        digest = hashlib.sha256()
        for filename in self.REQUIRED_FILES:
            digest.update((self.root / filename).read_bytes())
        return digest.hexdigest()
