#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.modeling.contracts import CapabilityStatus  # noqa: E402
from app.modeling.governance import GovernanceCatalog, GovernanceError  # noqa: E402


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(description="Fail-closed model capability governance checks.")
    command.add_argument(
        "--catalog-root",
        type=Path,
        default=REPO_ROOT / "backend/app/resources/model_governance",
    )
    subcommands = command.add_subparsers(dest="command", required=True)
    subcommands.add_parser("validate")

    model = subcommands.add_parser("model")
    model.add_argument("model_id")
    model.add_argument("--required-status", type=CapabilityStatus, default=CapabilityStatus.license_allowed)

    profile = subcommands.add_parser("profile")
    profile.add_argument("profile")

    artifact = subcommands.add_parser("artifact")
    artifact.add_argument("artifact_id")
    artifact.add_argument("path", type=Path)
    artifact.add_argument("--required-status", type=CapabilityStatus, default=CapabilityStatus.license_allowed)
    return command


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        catalog = GovernanceCatalog(args.catalog_root)
        if args.command == "validate":
            payload = {
                "policy_revision": catalog.policy_revision,
                "catalog_sha256": catalog.source_fingerprint(),
                "status": "valid",
            }
        elif args.command == "model":
            payload = catalog.require_model_status(args.model_id, args.required_status)
        elif args.command == "profile":
            catalog.validate_installed_profile(args.profile)
            payload = {"profile": args.profile, "status": "valid"}
        else:
            record = catalog.verify_artifact(args.artifact_id, args.path, args.required_status)
            payload = {"artifact_id": record.artifact_id, "sha256": record.sha256, "status": "valid"}
    except GovernanceError as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
