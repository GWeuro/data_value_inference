#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import random
from datetime import UTC, datetime, timedelta
from pathlib import Path

import yaml


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a deterministic non-business evaluation smoke fixture.")
    parser.add_argument("output_root", type=Path)
    parser.add_argument("--rows", type=int, default=1_000)
    args = parser.parse_args()
    if args.rows < 300:
        parser.error("--rows must be at least 300")
    args.output_root.mkdir(parents=True, exist_ok=True)
    snapshot = args.output_root / "synthetic_binary.csv"
    rng = random.Random(20260813)
    rows = []
    for index in range(args.rows):
        feature_1 = rng.gauss(0, 1)
        feature_2 = rng.gauss(0, 1)
        segment = index % 2
        logit = 1.4 * feature_1 - 0.8 * feature_2 + 0.25 * segment + rng.gauss(0, 0.7)
        outcome = int(rng.random() < 1 / (1 + math.exp(-logit)))
        rows.append((index, feature_1, feature_2, segment, outcome))
    with snapshot.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("entity_id", "feature_1", "feature_2", "segment", "outcome"))
        writer.writerows(rows)
    digest = hashlib.sha256(snapshot.read_bytes()).hexdigest()
    approved_at = datetime.now(UTC)
    contract = {
        "schema_version": "1.0",
        "dataset_id": "synthetic-smoke-v1",
        "snapshot_uri": snapshot.name,
        "snapshot_sha256": digest,
        "row_unit": "synthetic entity; not business evidence",
        "row_count": args.rows,
        "target": {
            "name": "outcome",
            "task_type": "binary_classification",
            "definition": "Synthetic Bernoulli outcome.",
            "observation_window": "synthetic instant",
            "prediction_horizon": "synthetic next step",
        },
        "features": {"allowed": ["feature_1", "feature_2", "segment"], "forbidden": []},
        "subgroup_columns": ["segment"],
        "split": {
            "strategy": "entity",
            "key": "entity_id",
            "test_size": 0.2,
            "seeds": [11, 23, 37, 53, 71],
        },
        "thresholds": {
            "primary_metric": "roc_auc",
            "higher_is_better": True,
            "minimum_detectable_effect": 0.01,
            "noninferiority_margin": 0.01,
            "absolute_slo": 0.7,
            "max_p95_latency_ms": 30_000,
            "max_peak_memory_mb": 16_384,
        },
        "privacy_class": "internal",
        "retention_until": (approved_at + timedelta(days=30)).isoformat(),
        "owner": "automated-smoke-test",
        "approved_at": approved_at.isoformat(),
    }
    contract_path = args.output_root / "synthetic_binary.contract.yml"
    contract_path.write_text(yaml.safe_dump(contract, sort_keys=False), encoding="utf-8")
    print(contract_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
