#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import random
from datetime import UTC, datetime, timedelta
from pathlib import Path

import yaml


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate deterministic causal validation data with a known ATE.")
    parser.add_argument("output_root", type=Path)
    parser.add_argument("--rows", type=int, default=5_000)
    parser.add_argument("--seed", type=int, default=20260813)
    args = parser.parse_args()
    if args.rows < 500:
        parser.error("--rows must be at least 500")
    args.output_root.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)
    snapshot = args.output_root / "synthetic_causal.csv"
    rows = []
    for _ in range(args.rows):
        age = rng.gauss(0, 1)
        prior_value = rng.gauss(0, 1)
        segment = rng.gauss(0, 1)
        propensity = 1 / (1 + __import__("math").exp(-0.5 * age + 0.35 * prior_value))
        treatment = int(rng.random() < propensity)
        heterogeneous_effect = 0.2 + 0.05 * segment
        outcome = heterogeneous_effect * treatment + 0.7 * age + 0.5 * prior_value + rng.gauss(0, 0.5)
        rows.append((age, prior_value, segment, treatment, outcome))
    with snapshot.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("age", "prior_value", "segment", "treatment", "outcome"))
        writer.writerows(rows)
    digest = hashlib.sha256(snapshot.read_bytes()).hexdigest()
    approved_at = datetime.now(UTC)
    contract = {
        "schema_version": "1.0",
        "study_id": f"synthetic-causal-smoke-seed-{args.seed}",
        "snapshot_uri": snapshot.name,
        "snapshot_sha256": digest,
        "row_count": args.rows,
        "question": {
            "unit": "synthetic entity",
            "treatment": "treatment",
            "outcome": "outcome",
            "estimand": "ATE",
            "time_order": "treatment precedes outcome by construction",
        },
        "confounders": ["age", "prior_value"],
        "effect_modifiers": ["segment"],
        "estimator_strategy": "dowhy_econml",
        "dag": "digraph {age -> treatment; age -> outcome; prior_value -> treatment; prior_value -> outcome; segment -> outcome; treatment -> outcome;}",
        "dag_revision": f"synthetic-dag-seed-{args.seed}",
        "temporal_order_confirmed": True,
        "thresholds": {
            "minimum_sample_size": 500,
            "minimum_propensity": 0.05,
            "maximum_propensity": 0.95,
            "minimum_overlap_fraction": 0.9,
            "maximum_refuter_relative_change": 0.25,
            "maximum_unobserved_confounder_relative_change": 0.5,
        },
        "known_effect_for_synthetic_validation": 0.2,
        "privacy_class": "internal",
        "retention_until": (approved_at + timedelta(days=30)).isoformat(),
        "owner": "automated-smoke-test",
        "approved_at": approved_at.isoformat(),
    }
    contract_path = args.output_root / "synthetic_causal.contract.yml"
    contract_path.write_text(yaml.safe_dump(contract, sort_keys=False), encoding="utf-8")
    print(contract_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
