#!/usr/bin/env python3
from __future__ import annotations

import os
import subprocess
import sys


def main() -> int:
    subprocess.run(
        [sys.executable, "scripts/gpu_preflight.py", "--artifact-root", "/models"],
        check=True,
    )
    os.execv(
        sys.executable,
        [
            sys.executable,
            "scripts/run_model_worker.py",
            "--kind",
            "predictive",
            "--profile",
            "tabular_gpu_eval_py311",
        ],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
