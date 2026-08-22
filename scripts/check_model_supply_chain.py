#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.modeling.governance import GovernanceCatalog, GovernanceError  # noqa: E402


LOCKS = {
    "predictive_champion_py311": "predictive-champion.lock",
    "tabular_eval_py311": "tabular-eval.lock",
    "tabular_gpu_eval_py311": "tabular-gpu-eval.lock",
    "causal_eval_py311": "causal-eval.lock",
}
REQUIRED_EVIDENCE = {
    "LICENSES/BSD-3-Clause.txt",
    "LICENSES/Apache-2.0.txt",
    "LICENSES/MIT.txt",
    "LICENSE_EVIDENCE.md",
    "MODEL_CARD_EVIDENCE.md",
    "MODEL_CARDS/TabICL-4dcd344e.md",
    "MODEL_CARDS/TabDPT-4462ffbd.md",
    "TRANSITIVE_LICENSE_FINDINGS.md",
    "THIRD_PARTY_NOTICES.md",
}
BLOCKED_TOKENS = ("limix", "tabpfn", "realtabpfn", "tabfm", "autogluon")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_lock(path: Path) -> None:
    if not path.is_file():
        raise GovernanceError(f"missing dependency lock: {path}")
    text = path.read_text(encoding="utf-8")
    if "--hash=sha256:" not in text:
        raise GovernanceError(f"dependency lock has no hashes: {path}")
    lowered = text.lower()
    for token in BLOCKED_TOKENS:
        if re.search(rf"(?m)^{re.escape(token)}(?:\[|=|\s)", lowered):
            raise GovernanceError(f"blocked package {token} found in {path}")


def check_transitive_license_policy(
    path: Path, catalog: GovernanceCatalog, profile: str
) -> None:
    locked = set(lock_versions(path))
    policy = catalog.transitive_license_policy
    blocked = set((policy.get("blocked_distributions") or {}).keys())
    actual = sorted(locked & blocked)
    expected = sorted((policy.get("profile_findings") or {}).get(profile) or [])
    if actual != expected:
        raise GovernanceError(
            f"transitive license findings drifted for {profile}: actual={actual}, expected={expected}"
        )
    profile_status = str(catalog.allowlist["profiles"][profile].get("status"))
    if actual and profile_status != "blocked":
        raise GovernanceError(f"profile {profile} contains blocked-license distributions")
    if not actual and profile_status == "blocked":
        raise GovernanceError(f"profile {profile} remains blocked without a current finding")


def normalize(name: str) -> str:
    return name.lower().replace("_", "-")


def lock_versions(path: Path) -> dict[str, str]:
    versions = {}
    for match in re.finditer(r"(?m)^([A-Za-z0-9_.-]+)==([^\s;\\]+)", path.read_text(encoding="utf-8")):
        versions[normalize(match.group(1))] = match.group(2)
    return versions


def check_sbom(path: Path, catalog: GovernanceCatalog, profile: str, lock: Path) -> None:
    if not path.is_file():
        raise GovernanceError(f"missing actual-environment SBOM: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    properties = {
        item["name"]: item["value"] for item in payload.get("metadata", {}).get("properties", [])
    }
    if properties.get("dvi:environment:actual") != "true":
        raise GovernanceError(f"SBOM is not from an actual environment: {profile}")
    if properties.get("dvi:governance:policy_revision") != catalog.policy_revision:
        raise GovernanceError(f"SBOM policy revision is stale: {profile}")
    if properties.get("dvi:governance:catalog_sha256") != catalog.source_fingerprint():
        raise GovernanceError(f"SBOM catalog fingerprint is stale: {profile}")
    expected = lock_versions(lock)
    actual = {
        normalize(str(item.get("name") or "")): str(item.get("version") or "")
        for item in payload.get("components", [])
    }
    actual.pop("data-value-inference", None)
    missing = sorted(set(expected) - set(actual))
    unexpected = sorted(set(actual) - set(expected))
    mismatched = {
        name: {"locked": expected[name], "sbom": actual[name]}
        for name in sorted(set(expected) & set(actual))
        if expected[name] != actual[name]
    }
    if missing or unexpected or mismatched:
        raise GovernanceError(
            f"SBOM/lock mismatch for {profile}; missing={missing}, "
            f"unexpected={unexpected}, mismatched={mismatched}"
        )
    profile_status = str(catalog.allowlist["profiles"][profile].get("status"))
    if profile_status != "blocked":
        inventory = (
            catalog.transitive_license_policy.get("profile_license_inventory") or {}
        ).get(profile) or {}
        inventory_names = {normalize(name) for name in inventory}
        if inventory_names != set(expected):
            raise GovernanceError(
                f"full license inventory/lock mismatch for {profile}; "
                f"missing={sorted(set(expected) - inventory_names)}, "
                f"unexpected={sorted(inventory_names - set(expected))}"
            )
        approved_expressions = set(
            catalog.transitive_license_policy.get("approved_spdx_expressions") or []
        )
        for component in payload.get("components", []):
            name = normalize(str(component.get("name") or ""))
            if name == "data-value-inference":
                continue
            item = inventory[name]
            if str(item.get("version")) != expected[name]:
                raise GovernanceError(f"license inventory version drifted for {name}")
            expressions = [
                str(entry.get("expression") or "") for entry in component.get("licenses", [])
            ]
            governed_expression = str(item.get("license_expression") or "")
            if expressions != [governed_expression] or not governed_expression:
                raise GovernanceError(f"SBOM license expression drifted for {name}")
            if governed_expression not in approved_expressions:
                raise GovernanceError(
                    f"license expression is not explicitly approved for {name}: "
                    f"{governed_expression}"
                )
            component_properties = {
                entry.get("name"): entry.get("value")
                for entry in component.get("properties", [])
            }
            if component_properties.get("dvi:license:review_status") != "reviewed":
                raise GovernanceError(f"distribution license has not been reviewed: {name}")
            evidence = component_properties.get("dvi:license:evidence")
            if not evidence or evidence == "[]":
                raise GovernanceError(f"distribution has no license evidence: {name}")
    blocked = sorted(
        name for name in actual if any(token in name for token in BLOCKED_TOKENS)
    )
    if blocked:
        raise GovernanceError(f"blocked packages found in SBOM for {profile}: {blocked}")


def check_vulnerability_report(path: Path, profile: str, lock: Path) -> None:
    if not path.is_file():
        raise GovernanceError(f"missing vulnerability report: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("profile") != profile or payload.get("status") != "passed":
        raise GovernanceError(f"vulnerability scan has not passed for {profile}")
    if payload.get("lock_sha256") != sha256(lock):
        raise GovernanceError(f"vulnerability report lock hash is stale for {profile}")
    if payload.get("vulnerabilities"):
        raise GovernanceError(f"vulnerability report is non-empty for {profile}")


def check_distribution_license_bundle(
    root: Path, catalog: GovernanceCatalog, profile: str, lock: Path
) -> None:
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        raise GovernanceError(f"missing collected distribution-license manifest: {profile}")
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    if payload.get("profile") != profile:
        raise GovernanceError(f"distribution-license manifest profile mismatch: {profile}")
    if payload.get("policy_revision") != catalog.policy_revision:
        raise GovernanceError(f"distribution-license policy revision is stale: {profile}")
    if payload.get("catalog_sha256") != catalog.source_fingerprint():
        raise GovernanceError(f"distribution-license catalog fingerprint is stale: {profile}")
    expected_versions = lock_versions(lock)
    inventory = (
        catalog.transitive_license_policy.get("profile_license_inventory") or {}
    ).get(profile) or {}
    if inventory and set(inventory) != set(expected_versions):
        raise GovernanceError(
            f"distribution-license inventory/lock component mismatch: {profile}"
        )
    profile_status = str(catalog.allowlist["profiles"][profile].get("status"))
    if not inventory and profile_status != "blocked":
        raise GovernanceError(
            f"allowed profile lacks a reviewed distribution-license inventory: {profile}"
        )
    review = payload.get("review") or {}
    expected_review = (
        catalog.transitive_license_policy.get("license_inventory_review") or {}
    ).get(profile)
    if inventory:
        normalized_expected_review = json.loads(
            json.dumps(expected_review, sort_keys=True, default=str)
        )
        if review != normalized_expected_review:
            raise GovernanceError(f"distribution-license review metadata drifted: {profile}")
    elif (
        review.get("reviewed_by") != "unreviewed"
        or review.get("legal_approval_status") != "pending"
        or not review.get("evidence_basis")
    ):
        raise GovernanceError(
            f"blocked profile lacks explicit pending license-review metadata: {profile}"
        )
    entries = {
        normalize(str(item.get("name") or "")): item
        for item in payload.get("distributions", [])
    }
    if set(entries) != set(expected_versions):
        raise GovernanceError(f"distribution-license bundle/lock component mismatch: {profile}")
    referenced = {"manifest.json"}
    for name, version in expected_versions.items():
        entry = entries[name]
        if str(entry.get("version")) != version:
            raise GovernanceError(f"distribution-license version drifted for {name}")
        governed = inventory.get(name)
        if governed:
            if entry.get("resolved_spdx_expression") != governed.get("license_expression"):
                raise GovernanceError(f"distribution-license expression drifted for {name}")
            if entry.get("review_status") != "reviewed":
                raise GovernanceError(f"distribution-license review status drifted for {name}")
        elif (
            entry.get("review_status") != "unreviewed"
            or not entry.get("resolved_spdx_expression")
        ):
            raise GovernanceError(
                f"blocked distribution lacks explicit unreviewed license status: {name}"
            )
        files = entry.get("files") or []
        if not files:
            raise GovernanceError(f"distribution-license evidence is missing for {name}")
        for item in files:
            relative = str(item.get("path") or "")
            evidence_path = (root / relative).resolve()
            try:
                evidence_path.relative_to(root.resolve())
            except ValueError as exc:
                raise GovernanceError(f"distribution-license path escapes bundle: {relative}") from exc
            if not evidence_path.is_file() or sha256(evidence_path) != item.get("sha256"):
                raise GovernanceError(f"distribution-license evidence hash mismatch: {relative}")
            referenced.add(relative)
    actual_files = {
        str(path.relative_to(root)) for path in root.rglob("*") if path.is_file()
    }
    if actual_files != referenced:
        raise GovernanceError(
            f"distribution-license bundle contains untracked files: "
            f"{sorted(actual_files - referenced)}"
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate model dependency and license supply-chain inputs.")
    parser.add_argument("--profile", choices=sorted(LOCKS))
    parser.add_argument("--validate-installed", action="store_true")
    args = parser.parse_args(argv)
    try:
        catalog = GovernanceCatalog.default()
        requirements_root = REPO_ROOT / "requirements/model"
        profiles = [args.profile] if args.profile else list(LOCKS)
        lock_hashes = {}
        for profile in profiles:
            lock = requirements_root / LOCKS[profile]
            check_lock(lock)
            check_transitive_license_policy(lock, catalog, profile)
            locked_versions = lock_versions(lock)
            expected = catalog.allowlist["profiles"][profile]["direct"]
            mismatch = {
                name: {"locked": locked_versions.get(normalize(name)), "expected": str(version)}
                for name, version in expected.items()
                if locked_versions.get(normalize(name)) != str(version)
            }
            if mismatch:
                raise GovernanceError(f"lock does not match governed direct versions for {profile}: {mismatch}")
            lock_hashes[profile] = sha256(lock)
            if args.validate_installed:
                catalog.validate_installed_profile(profile)
        evidence_root = REPO_ROOT / "third_party/model_governance"
        missing = sorted(item for item in REQUIRED_EVIDENCE if not (evidence_root / item).is_file())
        if missing:
            raise GovernanceError(f"missing license/model-card evidence: {missing}")
        for profile in profiles:
            if profile == "tabular_gpu_eval_py311":
                marker = evidence_root / "sbom/tabular_gpu_eval_py311.NOT_VALIDATED.md"
                if not marker.is_file():
                    raise GovernanceError("GPU profile requires an explicit not-validated marker or actual SBOM")
            else:
                check_sbom(
                    evidence_root / f"sbom/{profile}.cdx.json",
                    catalog,
                    profile,
                    requirements_root / LOCKS[profile],
                )
                check_vulnerability_report(
                    evidence_root / f"vulnerability/{profile}.json",
                    profile,
                    requirements_root / LOCKS[profile],
                )
                check_distribution_license_bundle(
                    evidence_root / f"distribution_licenses/{profile}",
                    catalog,
                    profile,
                    requirements_root / LOCKS[profile],
                )
    except GovernanceError as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(
        json.dumps(
            {
                "status": "valid",
                "policy_revision": catalog.policy_revision,
                "catalog_sha256": catalog.source_fingerprint(),
                "locks": lock_hashes,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
