#!/usr/bin/env python3
from __future__ import annotations

import json
import math
import os
import socket
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.modeling.adapters import build_estimator  # noqa: E402
from app.modeling.contracts import TaskType  # noqa: E402
from app.modeling.governance import GovernanceCatalog, GovernanceError  # noqa: E402
from app.modeling.evaluation import SplitResult, paired_block_bootstrap_interval  # noqa: E402


def main() -> int:
    import numpy as np
    from sklearn.datasets import make_classification, make_regression
    from sklearn.metrics import mean_squared_error, roc_auc_score

    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    catalog = GovernanceCatalog.default()
    catalog.validate_installed_profile("predictive_champion_py311")

    original_connect = socket.socket.connect

    def reject_network(*_args, **_kwargs):
        raise RuntimeError("golden smoke attempted network access")

    socket.socket.connect = reject_network
    try:
        x_classification, y_classification = make_classification(
            n_samples=400,
            n_features=12,
            n_informative=8,
            class_sep=1.5,
            random_state=20260813,
        )
        classifier = build_estimator(
            "xgboost-cpu",
            TaskType.binary_classification,
            seed=20260813,
            catalog=catalog,
        )
        classifier.fit(x_classification[:300], y_classification[:300])
        probability = classifier.predict_proba(x_classification[300:])[:, 1]
        auc = float(roc_auc_score(y_classification[300:], probability))
        if not 0.8 <= auc <= 1.0:
            raise GovernanceError(f"classification golden metric is outside its governed range: {auc}")

        x_regression, y_regression = make_regression(
            n_samples=400,
            n_features=10,
            n_informative=8,
            noise=5.0,
            random_state=20260813,
        )
        regressor = build_estimator(
            "xgboost-cpu", TaskType.regression, seed=20260813, catalog=catalog
        )
        regressor.fit(x_regression[:300], y_regression[:300])
        prediction = regressor.predict(x_regression[300:])
        rmse = float(mean_squared_error(y_regression[300:], prediction) ** 0.5)
        if not math.isfinite(rmse) or rmse > 100:
            raise GovernanceError(f"regression golden metric is outside its governed range: {rmse}")

        try:
            build_estimator(
                "tabicl-v2-classifier",
                TaskType.binary_classification,
                seed=20260813,
                catalog=catalog,
            )
        except GovernanceError as exc:
            if "blocked" not in str(exc):
                raise
        else:
            raise GovernanceError("blocked challenger did not fail closed")

        fallback = build_estimator(
            "xgboost-cpu",
            TaskType.binary_classification,
            seed=20260813,
            catalog=catalog,
        )
        fallback.fit(x_classification[:300], y_classification[:300])
        if not np.array_equal(fallback.predict(x_classification[300:]), classifier.predict(x_classification[300:])):
            raise GovernanceError("champion fallback is not deterministic")

        bootstrap_common = {
            "seed": 20260813,
            "calibration": {},
            "subgroups": [],
            "fit_time_ms": 0.0,
            "latency_ms": 0.0,
            "y_true": np.asarray([0.0, 0.0, 10.0, 10.0]),
            "probability": None,
            "block_keys": np.asarray(["entity-a", "entity-a", "entity-b", "entity-b"]),
        }
        challenger = SplitResult(
            primary=0.0,
            prediction=np.asarray([0.0, 0.0, 10.0, 10.0]),
            **bootstrap_common,
        )
        baseline = SplitResult(
            primary=2.0,
            prediction=np.asarray([2.0, 2.0, 8.0, 8.0]),
            **bootstrap_common,
        )
        block_delta, block_interval = paired_block_bootstrap_interval(
            [challenger],
            [baseline],
            task_type=TaskType.regression,
            primary_metric="mae",
            higher_is_better=False,
            samples=500,
        )
        if block_delta != 2.0 or block_interval[0] <= 0:
            raise GovernanceError("paired block bootstrap golden check failed")
    finally:
        socket.socket.connect = original_connect

    print(
        json.dumps(
            {
                "status": "passed",
                "profile": "predictive_champion_py311",
                "network": "blocked",
                "classification_roc_auc": auc,
                "regression_rmse": rmse,
                "blocked_challenger_fallback": "xgboost-cpu",
                "paired_block_bootstrap_delta": block_delta,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
