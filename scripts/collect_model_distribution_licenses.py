#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from importlib import metadata
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.modeling.governance import GovernanceCatalog, GovernanceError  # noqa: E402


LOCKS = {
    "predictive_champion_py311": "predictive-champion.lock",
    "tabular_eval_py311": "tabular-eval.lock",
    "causal_eval_py311": "causal-eval.lock",
}


def normalize(name: str) -> str:
    return name.lower().replace("_", "-")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe_filename(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)


def lock_versions(path: Path) -> dict[str, str]:
    versions = {}
    for match in re.finditer(
        r"(?m)^([A-Za-z0-9_.-]+)==([^\s;\\]+)", path.read_text(encoding="utf-8")
    ):
        versions[normalize(match.group(1))] = match.group(2)
    return versions


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Collect distribution LICENSE/COPYING/NOTICE evidence from an actual locked environment."
    )
    parser.add_argument("--profile", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    catalog = GovernanceCatalog.default()
    catalog.validate_installed_profile(args.profile, allow_blocked_for_audit=True)
    lock_name = LOCKS.get(args.profile)
    if not lock_name:
        raise GovernanceError(
            f"profile has no locally auditable CPU lock mapping: {args.profile}"
        )
    expected_versions = lock_versions(REPO_ROOT / "requirements/model" / lock_name)
    inventory = (
        catalog.transitive_license_policy.get("profile_license_inventory") or {}
    ).get(args.profile) or {}
    if inventory and set(inventory) != set(expected_versions):
        raise GovernanceError(
            f"reviewed license inventory/lock mismatch for {args.profile}"
        )
    output = args.output.resolve()
    if output.exists():
        raise GovernanceError(f"license output must not already exist: {output}")
    output.mkdir(parents=True)

    distributions = {
        normalize(str(item.metadata.get("Name") or "")): item
        for item in metadata.distributions()
        if normalize(str(item.metadata.get("Name") or "")) in expected_versions
    }
    if set(distributions) != set(expected_versions):
        raise GovernanceError(
            "installed distribution/lock mismatch; "
            f"missing={sorted(set(expected_versions) - set(distributions))}, "
            f"unexpected={sorted(set(distributions) - set(expected_versions))}"
        )

    entries = []
    for name in sorted(expected_versions):
        distribution = distributions[name]
        governed = inventory.get(name) or {}
        if distribution.version != expected_versions[name]:
            raise GovernanceError(f"locked distribution version drifted for {name}")
        distribution_root = output / f"{name}-{distribution.version}"
        distribution_root.mkdir()
        copied = []
        for file in distribution.files or []:
            if not file.name.lower().startswith(("license", "copying", "notice")):
                continue
            source = distribution.locate_file(file)
            if not source.is_file():
                continue
            destination = distribution_root / safe_filename(str(file))
            shutil.copyfile(source, destination)
            copied.append(
                {
                    "path": str(destination.relative_to(output)),
                    "sha256": sha256(destination),
                    "source_path": str(file),
                }
            )
        if not copied:
            value = str(
                distribution.metadata.get("License-Expression")
                or distribution.metadata.get("License")
                or "NOASSERTION"
            )
            destination = distribution_root / "METADATA-License.txt"
            destination.write_text(value + "\n", encoding="utf-8")
            copied.append(
                {
                    "path": str(destination.relative_to(output)),
                    "sha256": sha256(destination),
                    "source_path": "METADATA:License",
                }
            )
        entries.append(
            {
                "name": name,
                "version": distribution.version,
                "resolved_spdx_expression": str(
                    governed.get("license_expression")
                    or distribution.metadata.get("License-Expression")
                    or "NOASSERTION"
                ),
                "review_status": "reviewed" if governed else "unreviewed",
                "files": copied,
            }
        )

    review = (
        catalog.transitive_license_policy.get("license_inventory_review") or {}
    ).get(args.profile)
    if not isinstance(review, dict):
        review = {
            "reviewed_by": "unreviewed",
            "reviewed_at": None,
            "evidence_basis": (
                "Raw LICENSE/COPYING/NOTICE files collected from the actual locked "
                "environment; SPDX resolution and legal approval remain pending."
            ),
            "legal_approval_status": "pending",
        }
    manifest = {
        "schema_version": "1.0",
        "profile": args.profile,
        "policy_revision": catalog.policy_revision,
        "catalog_sha256": catalog.source_fingerprint(),
        "review": review,
        "distributions": entries,
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
