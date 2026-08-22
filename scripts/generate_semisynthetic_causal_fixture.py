#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import math
import random
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pandas as pd
import yaml


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Preserve an approved covariate distribution while simulating known treatment/outcome."
    )
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("output_root", type=Path)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--confounders", nargs="+", required=True)
    parser.add_argument("--effect-modifier", required=True)
    parser.add_argument("--known-ate", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=20260813)
    args = parser.parse_args()
    if not args.input_csv.is_file():
        parser.error("input_csv must be an existing approved local snapshot")
    if hashlib.sha256(args.input_csv.read_bytes()).hexdigest() != args.input_sha256.removeprefix(
        "sha256:"
    ):
        parser.error("input_csv SHA-256 does not match --input-sha256")
    frame = pd.read_csv(args.input_csv)
    columns = [*args.confounders, args.effect_modifier]
    missing = sorted(set(columns) - set(frame.columns))
    if missing:
        parser.error(f"missing required covariates: {missing}")
    if len(frame) < 500:
        parser.error("semi-synthetic validation requires at least 500 rows")
    if frame[columns].isna().any().any():
        parser.error("semi-synthetic generator rejects missing covariates")
    if any(frame[name].dtype.kind not in "biufc" for name in columns):
        parser.error("semi-synthetic generator currently requires numeric covariates")

    normalized = frame[columns].copy()
    for name in columns:
        scale = float(normalized[name].std()) or 1.0
        normalized[name] = (normalized[name] - float(normalized[name].mean())) / scale
    rng = random.Random(args.seed)
    confounding_score = normalized[args.confounders].mean(axis=1)
    propensities = confounding_score.map(lambda value: 1 / (1 + math.exp(-float(value))))
    treatment = [int(rng.random() < value) for value in propensities]
    heterogeneity = 0.05 * normalized[args.effect_modifier]
    noise = [rng.gauss(0, 0.5) for _ in range(len(frame))]
    outcome = (
        (args.known_ate + heterogeneity) * treatment
        + normalized[args.confounders].mean(axis=1)
        + noise
    )
    output = frame[columns].copy()
    output["treatment"] = treatment
    output["outcome"] = outcome

    args.output_root.mkdir(parents=True, exist_ok=True)
    snapshot = args.output_root / "semisynthetic_causal.csv"
    if snapshot.exists():
        parser.error(f"refusing to overwrite existing snapshot: {snapshot}")
    output.to_csv(snapshot, index=False)
    approved_at = datetime.now(UTC)
    digest = hashlib.sha256(snapshot.read_bytes()).hexdigest()
    dag_edges = [f"{name} -> treatment; {name} -> outcome;" for name in args.confounders]
    dag = "digraph {" + " ".join(dag_edges) + f" {args.effect_modifier} -> outcome; treatment -> outcome;}}"
    contract = {
        "schema_version": "1.0",
        "study_id": "semisynthetic-causal-validation-v1",
        "snapshot_uri": snapshot.name,
        "snapshot_sha256": digest,
        "row_count": len(output),
        "question": {
            "unit": "one row from the approved covariate snapshot",
            "treatment": "treatment",
            "outcome": "outcome",
            "estimand": "ATE",
            "time_order": "simulated treatment precedes simulated outcome by construction",
        },
        "confounders": args.confounders,
        "effect_modifiers": [args.effect_modifier],
        "estimator_strategy": "dowhy_econml",
        "dag": dag,
        "dag_revision": f"semisynthetic-dag-seed-{args.seed}",
        "temporal_order_confirmed": True,
        "thresholds": {
            "minimum_sample_size": 500,
            "minimum_propensity": 0.05,
            "maximum_propensity": 0.95,
            "minimum_overlap_fraction": 0.9,
            "maximum_refuter_relative_change": 0.25,
            "maximum_unobserved_confounder_relative_change": 0.5,
        },
        "known_effect_for_synthetic_validation": args.known_ate,
        "privacy_class": "restricted",
        "retention_until": (approved_at + timedelta(days=30)).isoformat(),
        "owner": args.owner,
        "approved_at": approved_at.isoformat(),
    }
    contract_path = args.output_root / "semisynthetic_causal.contract.yml"
    contract_path.write_text(yaml.safe_dump(contract, sort_keys=False), encoding="utf-8")
    print(contract_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
