#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.modeling.causal import run_causal_study  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a governed causal validation study.")
    parser.add_argument("contract", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--environment-lock", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=20260813)
    args = parser.parse_args()
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    evidence = run_causal_study(
        args.contract,
        args.output,
        environment_lock=args.environment_lock,
        seed=args.seed,
    )
    print(evidence.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
