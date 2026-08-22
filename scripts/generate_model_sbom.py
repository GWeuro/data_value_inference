#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import uuid
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.modeling.governance import GovernanceCatalog  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a CycloneDX SBOM from the actual isolated environment.")
    parser.add_argument("--profile", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    catalog = GovernanceCatalog.default()
    catalog.validate_installed_profile(args.profile, allow_blocked_for_audit=True)
    reviewed_licenses = (
        catalog.transitive_license_policy.get("profile_license_inventory") or {}
    ).get(args.profile, {})
    components = []
    for distribution in sorted(
        metadata.distributions(), key=lambda item: str(item.metadata.get("Name") or "").lower()
    ):
        name = str(distribution.metadata.get("Name") or "unknown")
        normalized_name = name.lower().replace("_", "-")
        version = str(distribution.version)
        reviewed = reviewed_licenses.get(normalized_name) or {}
        license_expression = str(
            reviewed.get("license_expression")
            or distribution.metadata.get("License-Expression")
            or "NOASSERTION"
        )
        license_evidence = []
        for file in distribution.files or []:
            basename = file.name.lower()
            if not basename.startswith(("license", "copying", "notice")):
                continue
            evidence_path = distribution.locate_file(file)
            if evidence_path.is_file():
                license_evidence.append(
                    {
                        "path": str(file),
                        "sha256": hashlib.sha256(evidence_path.read_bytes()).hexdigest(),
                    }
                )
        if not license_evidence:
            metadata_license = str(
                distribution.metadata.get("License-Expression")
                or distribution.metadata.get("License")
                or "NOASSERTION"
            )
            license_evidence.append(
                {
                    "path": "METADATA:License",
                    "sha256": hashlib.sha256(metadata_license.encode()).hexdigest(),
                }
            )
        components.append(
            {
                "type": "library",
                "bom-ref": f"pkg:pypi/{normalized_name}@{version}",
                "name": name,
                "version": version,
                "purl": f"pkg:pypi/{normalized_name}@{version}",
                "licenses": [{"expression": license_expression}],
                "properties": [
                    {
                        "name": "dvi:license:review_status",
                        "value": "reviewed" if reviewed else "unreviewed",
                    },
                    {
                        "name": "dvi:license:evidence",
                        "value": json.dumps(license_evidence, sort_keys=True),
                    },
                ],
            }
        )
    payload = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "serialNumber": f"urn:uuid:{uuid.uuid4()}",
        "version": 1,
        "metadata": {
            "timestamp": datetime.now(UTC).isoformat(),
            "component": {"type": "application", "name": args.profile, "version": catalog.policy_revision},
            "properties": [
                {"name": "dvi:governance:policy_revision", "value": catalog.policy_revision},
                {"name": "dvi:governance:catalog_sha256", "value": catalog.source_fingerprint()},
                {"name": "dvi:environment:actual", "value": "true"},
            ],
        },
        "components": components,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
