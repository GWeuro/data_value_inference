from __future__ import annotations

import hashlib
import json
import math
import resource
import statistics
import subprocess
import time
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Iterable

import yaml

from .adapters import CLASSIFICATION_TASKS, build_estimator
from .contracts import (
    AttributionEvidence,
    CapabilityStatus,
    DatasetContract,
    EvidenceDataset,
    GovernanceRef,
    MetricValue,
    ModelComparison,
    ModelEvidence,
    ModelIdentity,
    ModelMetrics,
    ProvenanceEvidence,
    RuntimeEvidence,
    SplitStrategy,
    TaskType,
    UncertaintyEvidence,
)
from .governance import GovernanceCatalog, GovernanceError, sha256_file


DEFAULT_CLASSIFICATION_MODELS = (
    "dummy-classifier",
    "logistic-regression",
    "hist-gradient-boosting",
    "xgboost-cpu-default",
    "xgboost-cpu",
)
DEFAULT_REGRESSION_MODELS = (
    "dummy-regressor",
    "linear-regression",
    "hist-gradient-boosting",
    "xgboost-cpu-default",
    "xgboost-cpu",
)


@dataclass(frozen=True)
class SplitResult:
    seed: int
    primary: float
    calibration: dict[str, float | None]
    subgroups: list[dict[str, Any]]
    fit_time_ms: float
    latency_ms: float
    y_true: Any
    prediction: Any
    probability: Any | None
    block_keys: Any


def stable_hash(payload: Any) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode()
    return hashlib.sha256(encoded).hexdigest()


def percentile_interval(values: Iterable[float], confidence: float = 0.95) -> tuple[float, float]:
    ordered = sorted(float(value) for value in values)
    if not ordered:
        raise ValueError("cannot calculate an interval from no values")
    tail = (1 - confidence) / 2
    low = max(0, min(len(ordered) - 1, math.floor(tail * len(ordered))))
    high = max(0, min(len(ordered) - 1, math.ceil((1 - tail) * len(ordered)) - 1))
    return ordered[low], ordered[high]


def paired_bootstrap_interval(
    challenger: list[float],
    baseline: list[float],
    *,
    higher_is_better: bool,
    seed: int = 20260813,
    samples: int = 10_000,
) -> tuple[float, tuple[float, float]]:
    if len(challenger) != len(baseline) or len(challenger) < 2:
        raise ValueError("paired comparison requires equal vectors with at least two observations")
    import random

    direction = 1.0 if higher_is_better else -1.0
    deltas = [direction * (left - right) for left, right in zip(challenger, baseline, strict=True)]
    rng = random.Random(seed)
    bootstrapped = [
        statistics.fmean(deltas[rng.randrange(len(deltas))] for _ in deltas) for _ in range(samples)
    ]
    return statistics.fmean(deltas), percentile_interval(bootstrapped)


def paired_block_bootstrap_interval(
    challenger: list[SplitResult],
    baseline: list[SplitResult],
    *,
    task_type: TaskType,
    primary_metric: str,
    higher_is_better: bool,
    seed: int = 20260813,
    samples: int = 2_000,
) -> tuple[float, tuple[float, float]]:
    if len(challenger) != len(baseline) or not challenger:
        raise ValueError("paired block bootstrap requires aligned non-empty split results")
    import numpy as np

    challenger_predictions = []
    baseline_predictions = []
    challenger_probabilities = []
    baseline_probabilities = []
    labels = []
    blocks = []
    for left, right in zip(challenger, baseline, strict=True):
        if not np.array_equal(left.y_true, right.y_true) or not np.array_equal(
            left.block_keys, right.block_keys
        ):
            raise GovernanceError("paired model results are not aligned on labels and bootstrap blocks")
        labels.append(np.asarray(left.y_true))
        challenger_predictions.append(np.asarray(left.prediction))
        baseline_predictions.append(np.asarray(right.prediction))
        blocks.append(np.asarray(left.block_keys))
        if task_type in CLASSIFICATION_TASKS:
            challenger_probabilities.append(np.asarray(left.probability))
            baseline_probabilities.append(np.asarray(right.probability))
    y_true = np.concatenate(labels)
    challenger_prediction = np.concatenate(challenger_predictions)
    baseline_prediction = np.concatenate(baseline_predictions)
    block_keys = np.concatenate(blocks)
    challenger_probability = (
        np.concatenate(challenger_probabilities, axis=0)
        if challenger_probabilities
        else None
    )
    baseline_probability = (
        np.concatenate(baseline_probabilities, axis=0) if baseline_probabilities else None
    )

    def metric(prediction: Any, probability: Any | None, indices: Any) -> float:
        if task_type in CLASSIFICATION_TASKS:
            value, _ = _classification_metrics(
                task_type,
                primary_metric,
                y_true[indices],
                probability[indices],
                prediction[indices],
            )
        else:
            value, _ = _regression_metrics(
                primary_metric, y_true[indices], prediction[indices]
            )
        return value

    direction = 1.0 if higher_is_better else -1.0
    full = np.arange(len(y_true))
    point_delta = direction * (
        metric(challenger_prediction, challenger_probability, full)
        - metric(baseline_prediction, baseline_probability, full)
    )
    unique_blocks = np.unique(block_keys)
    if len(unique_blocks) < 2:
        raise GovernanceError("paired bootstrap requires at least two independent blocks")
    rng = np.random.default_rng(seed)
    bootstrapped = []
    for _ in range(samples):
        sampled = rng.choice(unique_blocks, size=len(unique_blocks), replace=True)
        indices = np.concatenate([np.flatnonzero(block_keys == block) for block in sampled])
        try:
            delta = direction * (
                metric(challenger_prediction, challenger_probability, indices)
                - metric(baseline_prediction, baseline_probability, indices)
            )
        except (GovernanceError, ValueError):
            continue
        if math.isfinite(delta):
            bootstrapped.append(float(delta))
    if len(bootstrapped) < samples // 2:
        raise GovernanceError("too few valid paired block bootstrap samples")
    return float(point_delta), percentile_interval(bootstrapped)


def expected_calibration_error(y_true: Any, probability: Any, bins: int = 10) -> float:
    import numpy as np

    labels = np.asarray(y_true, dtype=float)
    scores = np.asarray(probability, dtype=float)
    edges = np.linspace(0.0, 1.0, bins + 1)
    total = len(labels)
    error = 0.0
    for index in range(bins):
        inclusive = index == bins - 1
        mask = (scores >= edges[index]) & ((scores <= edges[index + 1]) if inclusive else (scores < edges[index + 1]))
        count = int(mask.sum())
        if count:
            error += (count / total) * abs(float(labels[mask].mean()) - float(scores[mask].mean()))
    return error


def load_dataset_contract(path: Path) -> DatasetContract:
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    return DatasetContract.model_validate(payload)


def _resolve_snapshot(contract: DatasetContract, contract_path: Path) -> Path:
    uri = contract.snapshot_uri
    if uri.startswith("file://"):
        path = Path(uri[7:])
    elif "://" in uri:
        raise GovernanceError("dataset snapshot must be a local immutable file URI")
    else:
        path = contract_path.parent / uri
    path = path.resolve()
    if not path.is_file():
        raise GovernanceError(f"dataset snapshot is missing: {path}")
    digest = contract.snapshot_sha256.removeprefix("sha256:")
    if sha256_file(path) != digest:
        raise GovernanceError("dataset snapshot SHA-256 does not match its contract")
    return path


def _load_frame(path: Path) -> Any:
    import pandas as pd

    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    if path.suffix.lower() in {".parquet", ".pq"}:
        return pd.read_parquet(path)
    raise GovernanceError("only CSV and Parquet snapshots are supported")


def _split(frame: Any, contract: DatasetContract, seed: int) -> tuple[Any, Any]:
    from sklearn.model_selection import GroupShuffleSplit, train_test_split

    if contract.split.strategy == SplitStrategy.time:
        ordered = frame.sort_values(contract.split.key, kind="stable")
        split_index = contract.split.seeds.index(seed)
        total_holdout = max(len(contract.split.seeds), int(len(ordered) * contract.split.test_size))
        window = total_holdout // len(contract.split.seeds)
        if window < 1 or len(ordered) - total_holdout < 2:
            raise GovernanceError("time split has insufficient rows for expanding-window evaluation")
        test_start = len(ordered) - total_holdout + split_index * window
        test_end = (
            len(ordered)
            if split_index == len(contract.split.seeds) - 1
            else test_start + window
        )
        return ordered.iloc[:test_start], ordered.iloc[test_start:test_end]
    if contract.split.strategy in {SplitStrategy.group, SplitStrategy.entity}:
        splitter = GroupShuffleSplit(n_splits=1, test_size=contract.split.test_size, random_state=seed)
        train_indices, test_indices = next(splitter.split(frame, groups=frame[contract.split.key]))
        return frame.iloc[train_indices], frame.iloc[test_indices]
    train, test = train_test_split(
        frame,
        test_size=contract.split.test_size,
        random_state=seed,
        stratify=frame[contract.target.name] if contract.target.task_type in CLASSIFICATION_TASKS else None,
    )
    return train, test


def _classification_metrics(
    task_type: TaskType,
    primary_metric: str,
    y_true: Any,
    probability: Any,
    prediction: Any,
) -> tuple[float, dict[str, float | None]]:
    from sklearn.metrics import (
        accuracy_score,
        average_precision_score,
        brier_score_loss,
        f1_score,
        log_loss,
        roc_auc_score,
    )
    from sklearn.preprocessing import label_binarize

    if task_type == TaskType.binary_classification:
        positive = probability[:, 1]
        metrics = {
            "roc_auc": float(roc_auc_score(y_true, positive)),
            "pr_auc": float(average_precision_score(y_true, positive)),
            "f1": float(f1_score(y_true, prediction)),
            "log_loss": float(log_loss(y_true, probability)),
            "brier": float(brier_score_loss(y_true, positive)),
            "ece": float(expected_calibration_error(y_true, positive)),
            "accuracy": float(accuracy_score(y_true, prediction)),
        }
    else:
        classes = sorted(set(y_true))
        binary = label_binarize(y_true, classes=classes)
        metrics = {
            "roc_auc": float(roc_auc_score(y_true, probability, multi_class="ovr", average="macro")),
            "pr_auc": float(average_precision_score(binary, probability, average="macro")),
            "f1": float(f1_score(y_true, prediction, average="macro")),
            "log_loss": float(log_loss(y_true, probability)),
            "brier": None,
            "ece": None,
            "accuracy": float(accuracy_score(y_true, prediction)),
        }
    if primary_metric not in metrics or metrics[primary_metric] is None:
        raise GovernanceError(
            f"unsupported classification primary_metric={primary_metric!r} for {task_type.value}"
        )
    return float(metrics[primary_metric]), metrics


def _regression_metrics(
    primary_metric: str, y_true: Any, prediction: Any
) -> tuple[float, dict[str, float | None]]:
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

    rmse = float(mean_squared_error(y_true, prediction) ** 0.5)
    metrics = {
        "rmse": rmse,
        "mae": float(mean_absolute_error(y_true, prediction)),
        "r2": float(r2_score(y_true, prediction)),
    }
    if primary_metric not in metrics:
        raise GovernanceError(f"unsupported regression primary_metric={primary_metric!r}")
    return float(metrics[primary_metric]), metrics


def _subgroup_metrics(
    task_type: TaskType,
    test: Any,
    prediction: Any,
    probability: Any | None,
    subgroup_columns: list[str],
    target_name: str,
    primary_metric: str,
) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    for column in subgroup_columns:
        counts = test[column].value_counts(dropna=False)
        for group_value, count in counts.items():
            if count < 20:
                output.append(
                    {"column": column, "value": str(group_value), "sample_size": int(count), "status": "insufficient_sample"}
                )
                continue
            positions = test[column].reset_index(drop=True).eq(group_value).to_numpy()
            labels = test[target_name].reset_index(drop=True).to_numpy()[positions]
            group_prediction = prediction[positions]
            try:
                if task_type in CLASSIFICATION_TASKS:
                    primary, _ = _classification_metrics(
                        task_type,
                        primary_metric,
                        labels,
                        probability[positions],
                        group_prediction,
                    )
                else:
                    primary, _ = _regression_metrics(primary_metric, labels, group_prediction)
                output.append(
                    {"column": column, "value": str(group_value), "sample_size": int(count), "primary_metric": primary, "status": "measured"}
                )
            except ValueError:
                output.append(
                    {"column": column, "value": str(group_value), "sample_size": int(count), "status": "metric_undefined"}
                )
    return output


def _attributions(estimator: Any, feature_names: list[str]) -> AttributionEvidence | None:
    candidate = estimator
    if hasattr(estimator, "steps"):
        candidate = estimator.steps[-1][1]
    values = getattr(candidate, "feature_importances_", None)
    method = "model_feature_importance"
    if values is None:
        values = getattr(candidate, "coef_", None)
        method = "absolute_coefficient"
    if values is None:
        return None
    import numpy as np

    flattened = np.abs(np.asarray(values)).reshape(-1)
    if len(flattened) != len(feature_names):
        return None
    ranked = sorted(zip(feature_names, flattened.tolist(), strict=True), key=lambda item: item[1], reverse=True)
    return AttributionEvidence(
        method=method,
        background_definition="training fold; predictive association only",
        top_features=[{"feature": name, "importance": float(value)} for name, value in ranked[:20]],
    )


def _code_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown-commit"


def evaluate_models(
    contract_path: Path,
    output_root: Path,
    *,
    model_ids: list[str] | None = None,
    baseline_model_id: str | None = None,
    artifact_root: Path | None = None,
    device: str = "cpu",
    environment_lock: Path,
    catalog: GovernanceCatalog | None = None,
    replicate_id: int = 1,
) -> list[Path]:
    catalog = catalog or GovernanceCatalog.default()
    if not 1 <= replicate_id <= 10:
        raise GovernanceError("replicate_id must be between 1 and 10")
    contract = load_dataset_contract(contract_path)
    snapshot = _resolve_snapshot(contract, contract_path)
    frame = _load_frame(snapshot)
    required_columns = set(contract.features.allowed) | {contract.target.name, contract.split.key}
    missing = sorted(required_columns - set(frame.columns))
    if missing:
        raise GovernanceError(f"dataset is missing contracted columns: {missing}")
    if len(frame) != contract.row_count:
        raise GovernanceError(f"dataset row count mismatch: {len(frame)} != {contract.row_count}")
    non_numeric = [name for name in contract.features.allowed if not frame[name].dtype.kind in "biufc"]
    if non_numeric:
        raise GovernanceError(f"evaluation protocol currently requires numeric features: {non_numeric}")
    if not environment_lock.is_file():
        raise GovernanceError(f"environment lock is missing: {environment_lock}")

    supported_metrics = (
        {"roc_auc", "pr_auc", "f1", "log_loss", "accuracy"}
        if contract.target.task_type in CLASSIFICATION_TASKS
        else {"rmse", "mae", "r2"}
    )
    if contract.thresholds.primary_metric not in supported_metrics:
        raise GovernanceError(
            f"unsupported primary_metric={contract.thresholds.primary_metric!r}; "
            f"supported={sorted(supported_metrics)}"
        )
    lower_is_better = {"log_loss", "rmse", "mae"}
    expected_higher_is_better = contract.thresholds.primary_metric not in lower_is_better
    if contract.thresholds.higher_is_better != expected_higher_is_better:
        raise GovernanceError(
            f"higher_is_better={contract.thresholds.higher_is_better} conflicts with "
            f"primary_metric={contract.thresholds.primary_metric}"
        )

    if model_ids is None:
        model_ids = list(
            DEFAULT_CLASSIFICATION_MODELS
            if contract.target.task_type in CLASSIFICATION_TASKS
            else DEFAULT_REGRESSION_MODELS
        )
    baseline_model_id = baseline_model_id or "xgboost-cpu"
    if baseline_model_id not in model_ids:
        raise GovernanceError("baseline model must be included in the fair evaluation run")

    protocol = {
        "contract": contract.model_dump(mode="json"),
        "models": model_ids,
        "baseline": baseline_model_id,
        "device": device,
        "bootstrap_samples": 2_000,
        "replicate_id": replicate_id,
    }
    protocol_hash = stable_hash(protocol)
    lock_hash = sha256_file(environment_lock)
    run_results: dict[str, list[SplitResult]] = {}
    failed_models: dict[str, tuple[dict[str, Any], str]] = {}
    attributions: dict[str, AttributionEvidence | None] = {}
    peak_memory: dict[str, float] = {}

    for model_id in model_ids:
        model_record = catalog.model(model_id)
        try:
            _validate_model_bounds(model_record, contract, frame, device)
            results: list[SplitResult] = []
            last_estimator = None
            before_peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            for seed in contract.split.seeds:
                train, test = _split(frame, contract, seed)
                estimator_seed = seed + (replicate_id - 1) * 1_000_003
                feature_names = contract.features.allowed
                x_train = train[feature_names]
                y_train = train[contract.target.name]
                x_test = test[feature_names]
                y_test = test[contract.target.name]
                estimator = build_estimator(
                    model_id,
                    contract.target.task_type,
                    seed=estimator_seed,
                    catalog=catalog,
                    artifact_root=artifact_root,
                    device=device,
                )
                fit_start = time.perf_counter()
                estimator.fit(x_train, y_train)
                fit_time_ms = (time.perf_counter() - fit_start) * 1_000
                predict_start = time.perf_counter()
                prediction = estimator.predict(x_test)
                probability = (
                    estimator.predict_proba(x_test)
                    if contract.target.task_type in CLASSIFICATION_TASKS
                    else None
                )
                latency_ms = (time.perf_counter() - predict_start) * 1_000
                if contract.target.task_type in CLASSIFICATION_TASKS:
                    primary, calibration = _classification_metrics(
                        contract.target.task_type,
                        contract.thresholds.primary_metric,
                        y_test,
                        probability,
                        prediction,
                    )
                else:
                    primary, calibration = _regression_metrics(
                        contract.thresholds.primary_metric, y_test, prediction
                    )
                subgroups = _subgroup_metrics(
                    contract.target.task_type,
                    test,
                    prediction,
                    probability,
                    contract.subgroup_columns,
                    contract.target.name,
                    contract.thresholds.primary_metric,
                )
                import numpy as np

                if contract.split.strategy == SplitStrategy.time:
                    block_keys = np.asarray([f"time-window:{seed}"] * len(test))
                elif contract.split.strategy in {SplitStrategy.group, SplitStrategy.entity}:
                    block_keys = test[contract.split.key].astype(str).to_numpy()
                else:
                    block_keys = np.asarray(
                        [f"row:{index}" for index in test.index.to_numpy()]
                    )
                results.append(
                    SplitResult(
                        estimator_seed,
                        primary,
                        calibration,
                        subgroups,
                        fit_time_ms,
                        latency_ms,
                        y_test.to_numpy(),
                        prediction,
                        probability,
                        block_keys,
                    )
                )
                last_estimator = estimator
            after_peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            peak_memory[model_id] = max(0.0, float(after_peak - before_peak) / 1024)
            run_results[model_id] = results
            attributions[model_id] = _attributions(last_estimator, contract.features.allowed)
        except Exception as exc:
            if model_id == baseline_model_id:
                raise GovernanceError(
                    f"baseline model {model_id} failed; no governed fallback is available: {exc}"
                ) from exc
            failed_models[model_id] = (model_record, f"{type(exc).__name__}: {exc}")

    output_root.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for model_id, results in run_results.items():
        values = [item.primary for item in results]
        if model_id == baseline_model_id:
            delta, delta_ci = 0.0, (0.0, 0.0)
        else:
            delta, delta_ci = paired_block_bootstrap_interval(
                results,
                run_results[baseline_model_id],
                task_type=contract.target.task_type,
                primary_metric=contract.thresholds.primary_metric,
                higher_is_better=contract.thresholds.higher_is_better,
            )
        margin = contract.thresholds.noninferiority_margin
        mde = contract.thresholds.minimum_detectable_effect
        noninferiority = delta_ci[0] >= -margin
        improvement = delta_ci[0] >= mde
        model_record = catalog.model(model_id)
        status = CapabilityStatus(model_record["status"])
        absolute_slo_pass = None
        if contract.thresholds.absolute_slo is not None:
            mean_primary = statistics.fmean(values)
            absolute_slo_pass = (
                mean_primary >= contract.thresholds.absolute_slo
                if contract.thresholds.higher_is_better
                else mean_primary <= contract.thresholds.absolute_slo
            )
        within_slo = (
            percentile_interval([item.latency_ms for item in results], confidence=0.90)[1]
            <= contract.thresholds.max_p95_latency_ms
            and peak_memory[model_id] <= contract.thresholds.max_peak_memory_mb
        )
        comparison_pass = model_id == baseline_model_id or improvement
        evidence_status = (
            "accepted"
            if status in {
                CapabilityStatus.evaluation_approved,
                CapabilityStatus.shadow_approved,
                CapabilityStatus.production_approved,
            }
            and noninferiority
            and comparison_pass
            and within_slo
            and absolute_slo_pass is not False
            else "rejected"
        )
        warnings = []
        if status == CapabilityStatus.license_allowed:
            warnings.append("License is allowlisted, but project evaluation approval has not been granted.")
        if not improvement and model_id != baseline_model_id:
            warnings.append("Pre-registered minimum detectable improvement was not demonstrated.")
        calibration_keys = sorted({key for result in results for key in result.calibration})
        averaged_calibration = {
            key: (
                statistics.fmean(float(result.calibration[key]) for result in results if result.calibration.get(key) is not None)
                if any(result.calibration.get(key) is not None for result in results)
                else None
            )
            for key in calibration_keys
        }
        evidence = ModelEvidence(
            evidence_id=f"mev-{uuid.uuid4()}",
            status=evidence_status,
            governance=GovernanceRef(
                policy_revision=catalog.policy_revision,
                capability_status=status,
                approval_id=f"catalog:{catalog.source_fingerprint()}",
            ),
            task=contract.target,
            dataset=EvidenceDataset(
                snapshot_hash=contract.snapshot_sha256,
                row_count=contract.row_count,
                feature_count=len(contract.features.allowed),
                split_strategy=contract.split.strategy,
                test_window=(
                    f"{len(contract.split.seeds)} expanding time windows"
                    if contract.split.strategy == SplitStrategy.time
                    else f"{len(contract.split.seeds)} paired seeded splits"
                ),
            ),
            model=ModelIdentity(
                model_id=model_id,
                provider=str(model_record["package_id"]),
                package_version=_package_version(str(model_record["package_id"])),
                source_commit=_package_commit(
                    catalog,
                    str(model_record["package_id"]),
                    _package_version(str(model_record["package_id"])),
                ),
                artifact_sha256=(
                    catalog.artifact(str(model_record["artifact_id"])).sha256 if model_record.get("artifact_id") else None
                ),
                config_hash=stable_hash(
                    {"model_id": model_id, "device": device, "replicate_id": replicate_id}
                ),
            ),
            metrics=ModelMetrics(
                primary=MetricValue(
                    name=contract.thresholds.primary_metric,
                    value=statistics.fmean(values),
                    ci95=percentile_interval(values),
                ),
                calibration=averaged_calibration,
                subgroups=[entry for result in results for entry in result.subgroups],
            ),
            comparison=ModelComparison(
                baseline_model_id=baseline_model_id,
                metric_delta=delta,
                delta_ci95=delta_ci,
                noninferiority_pass=noninferiority,
                improvement_pass=improvement,
                absolute_slo_pass=absolute_slo_pass,
            ),
            uncertainty=UncertaintyEvidence(
                method="paired entity/group/time-block bootstrap"
            ),
            attributions=attributions[model_id],
            runtime=RuntimeEvidence(
                device="cuda" if device.startswith("cuda") else "cpu",
                mean_fit_time_ms=statistics.fmean(item.fit_time_ms for item in results),
                mean_batch_latency_ms=statistics.fmean(item.latency_ms for item in results),
                p95_latency_ms=percentile_interval([item.latency_ms for item in results], confidence=0.90)[1],
                peak_memory_mb=peak_memory[model_id],
            ),
            provenance=ProvenanceEvidence(
                code_commit=_code_commit(),
                environment_lock_hash=lock_hash,
                evaluation_protocol_hash=protocol_hash,
                random_seeds=[item.seed for item in results],
            ),
            warnings=warnings,
        )
        path = output_root / f"{model_id}.model_evidence.json"
        path.write_text(evidence.model_dump_json(indent=2), encoding="utf-8")
        paths.append(path)
    for model_id, (model_record, error) in failed_models.items():
        package_id = str(model_record["package_id"])
        package_version = _package_version(package_id)
        evidence = ModelEvidence(
            evidence_id=f"mev-{uuid.uuid4()}",
            status="failed",
            governance=GovernanceRef(
                policy_revision=catalog.policy_revision,
                capability_status=CapabilityStatus(model_record["status"]),
                approval_id=f"catalog:{catalog.source_fingerprint()}",
            ),
            task=contract.target,
            dataset=EvidenceDataset(
                snapshot_hash=contract.snapshot_sha256,
                row_count=contract.row_count,
                feature_count=len(contract.features.allowed),
                split_strategy=contract.split.strategy,
                test_window="model execution failed before complete evaluation",
            ),
            model=ModelIdentity(
                model_id=model_id,
                provider=package_id,
                package_version=package_version,
                source_commit=_package_commit(catalog, package_id, package_version),
                artifact_sha256=(
                    catalog.artifact(str(model_record["artifact_id"])).sha256
                    if model_record.get("artifact_id")
                    else None
                ),
                config_hash=stable_hash(
                    {"model_id": model_id, "device": device, "replicate_id": replicate_id}
                ),
            ),
            provenance=ProvenanceEvidence(
                code_commit=_code_commit(),
                environment_lock_hash=lock_hash,
                evaluation_protocol_hash=protocol_hash,
                random_seeds=[
                    seed + (replicate_id - 1) * 1_000_003 for seed in contract.split.seeds
                ],
            ),
            warnings=[f"MODEL_EXECUTION_FAILED: {error}", "Champion fallback is required."],
        )
        path = output_root / f"{model_id}.model_evidence.json"
        path.write_text(evidence.model_dump_json(indent=2), encoding="utf-8")
        paths.append(path)
    manifest = {
        "schema_version": "1.0",
        "generated_at": datetime.now(UTC).isoformat(),
        "dataset_id": contract.dataset_id,
        "protocol_sha256": protocol_hash,
        "evidence_files": [path.name for path in paths],
    }
    (output_root / "evaluation_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return paths


def _validate_model_bounds(
    model_record: dict[str, Any], contract: DatasetContract, frame: Any, device: str
) -> None:
    devices = set(model_record.get("devices") or [])
    normalized_device = "cuda" if device.startswith("cuda") else "cpu"
    if normalized_device not in devices:
        raise GovernanceError(
            f"model {model_record.get('model_id')} does not support device={normalized_device}"
        )
    bounds = model_record.get("validated_bounds")
    if not isinstance(bounds, dict):
        raise GovernanceError(f"model {model_record.get('model_id')} has no validated_bounds")
    checks = {
        "min_rows": (len(frame), lambda actual, bound: actual >= bound),
        "max_rows": (len(frame), lambda actual, bound: actual <= bound),
        "min_features": (len(contract.features.allowed), lambda actual, bound: actual >= bound),
        "max_features": (len(contract.features.allowed), lambda actual, bound: actual <= bound),
    }
    if contract.target.task_type in CLASSIFICATION_TASKS:
        checks["max_classes"] = (
            int(frame[contract.target.name].nunique(dropna=False)),
            lambda actual, bound: actual <= bound,
        )
    for name, (actual, predicate) in checks.items():
        bound = bounds.get(name)
        if bound in (None, "pending_internal_eval"):
            if CapabilityStatus(model_record["status"]) != CapabilityStatus.license_allowed:
                raise GovernanceError(
                    f"model {model_record.get('model_id')} cannot be approved while {name} is pending"
                )
            continue
        if not predicate(actual, int(bound)):
            raise GovernanceError(
                f"model {model_record.get('model_id')} violates {name}: actual={actual}, bound={bound}"
            )


def _package_version(package_id: str) -> str:
    from importlib import metadata

    return metadata.version(package_id)


def _package_commit(catalog: GovernanceCatalog, package_id: str, version: str) -> str:
    for package in catalog.allowlist.get("packages") or []:
        if package.get("package_id") == package_id:
            if str(package.get("version")) == version:
                return str(package["source_commit"])
            allowed = package.get("allowed_versions") or {}
            if version in allowed:
                return str(allowed[version]["source_commit"])
            raise GovernanceError(f"package version is absent from allowlist: {package_id}=={version}")
    raise GovernanceError(f"package is absent from allowlist: {package_id}")
