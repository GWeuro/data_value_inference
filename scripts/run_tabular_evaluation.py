#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.modeling.evaluation import evaluate_models  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a governed, paired tabular evaluation.")
    parser.add_argument("contract", type=Path)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--environment-lock", type=Path, required=True)
    parser.add_argument("--artifact-root", type=Path)
    parser.add_argument("--baseline", default="xgboost-cpu")
    parser.add_argument("--models", nargs="+")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--replicate-id", type=int, default=1)
    args = parser.parse_args()
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    paths = evaluate_models(
        args.contract,
        args.output_root,
        model_ids=args.models,
        baseline_model_id=args.baseline,
        artifact_root=args.artifact_root,
        device=args.device,
        environment_lock=args.environment_lock,
        replicate_id=args.replicate_id,
    )
    for path in paths:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
