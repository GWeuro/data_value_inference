#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aggregate repeated synthetic/semisynthetic causal evidence into bias and CI coverage."
    )
    parser.add_argument("evidence", nargs="+", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--minimum-runs", type=int, default=5)
    parser.add_argument("--minimum-coverage", type=float, default=0.8)
    parser.add_argument("--maximum-absolute-bias", type=float, default=0.05)
    args = parser.parse_args()
    if len(args.evidence) < args.minimum_runs:
        parser.error(f"at least {args.minimum_runs} evidence files are required")
    rows = []
    for path in args.evidence:
        payload = json.loads(path.read_text(encoding="utf-8"))
        estimate = payload.get("estimate")
        sensitivity = (payload.get("diagnostics") or {}).get("sensitivity") or {}
        known_effect = sensitivity.get("known_effect")
        if not estimate or known_effect is None:
            parser.error(f"evidence lacks estimate or known_effect: {path}")
        lower, upper = estimate["interval"]
        rows.append(
            {
                "path": str(path),
                "status": payload["status"],
                "estimate": float(estimate["value"]),
                "known_effect": float(known_effect),
                "bias": float(estimate["value"]) - float(known_effect),
                "covered": float(lower) <= float(known_effect) <= float(upper),
            }
        )
    mean_bias = statistics.fmean(row["bias"] for row in rows)
    coverage = statistics.fmean(float(row["covered"]) for row in rows)
    technical_pass = all(row["status"] not in {"failed", "not_identified"} for row in rows)
    passed = (
        technical_pass
        and abs(mean_bias) <= args.maximum_absolute_bias
        and coverage >= args.minimum_coverage
    )
    summary = {
        "schema_version": "1.0",
        "status": "passed" if passed else "failed",
        "run_count": len(rows),
        "mean_bias": mean_bias,
        "coverage_95": coverage,
        "thresholds": {
            "maximum_absolute_bias": args.maximum_absolute_bias,
            "minimum_coverage": args.minimum_coverage,
        },
        "runs": rows,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(args.output)
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
