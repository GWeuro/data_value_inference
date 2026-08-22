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


def main() -> int:
    parser = argparse.ArgumentParser(description="Fail-closed CUDA and model artifact preflight.")
    parser.add_argument("--artifact-root", required=True, type=Path)
    parser.add_argument("--minimum-memory-gb", type=float, default=12.0)
    parser.add_argument(
        "--artifacts",
        nargs="+",
        default=[
            "tabicl-classifier-v2-20260212",
            "tabicl-regressor-v2-20260212",
            "tabdpt-v1-2",
            "tabdpt-v1-1",
        ],
    )
    args = parser.parse_args()
    try:
        import torch

        if not torch.cuda.is_available() or torch.cuda.device_count() < 1:
            raise GovernanceError("CUDA device is unavailable")
        properties = torch.cuda.get_device_properties(0)
        memory_gb = properties.total_memory / (1024**3)
        if memory_gb < args.minimum_memory_gb:
            raise GovernanceError(
                f"CUDA memory is below the governed minimum: {memory_gb:.1f} < {args.minimum_memory_gb:.1f} GiB"
            )
        catalog = GovernanceCatalog.default()
        catalog.validate_installed_profile("tabular_gpu_eval_py311")
        verified = []
        for artifact_id in args.artifacts:
            record = catalog.artifact(artifact_id)
            catalog.verify_artifact(
                artifact_id,
                args.artifact_root / record.filename,
                CapabilityStatus.license_allowed,
            )
            verified.append({"artifact_id": artifact_id, "sha256": record.sha256})
    except (GovernanceError, ImportError) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(
        json.dumps(
            {
                "status": "valid",
                "cuda_device": properties.name,
                "cuda_memory_gb": round(memory_gb, 2),
                "artifacts": verified,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
