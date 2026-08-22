#!/usr/bin/env python3
from __future__ import annotations

import argparse
import asyncio
import os
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.modeling.worker import run_worker  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run one isolated model capability worker.")
    parser.add_argument("--kind", choices=("predictive", "causal"), required=True)
    parser.add_argument(
        "--profile",
        choices=(
            "predictive_champion_py311",
            "tabular_eval_py311",
            "tabular_gpu_eval_py311",
            "causal_eval_py311",
        ),
        required=True,
    )
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    asyncio.run(run_worker(args.kind, args.profile, once=args.once))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
