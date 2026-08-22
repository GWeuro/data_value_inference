from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class MonitoringAlert:
    code: str
    severity: str
    observed: float
    threshold: float


def population_stability_index(reference: list[float], current: list[float], epsilon: float = 1e-6) -> float:
    if len(reference) != len(current) or not reference:
        raise ValueError("PSI requires non-empty aligned histogram proportions")
    if any(value < 0 for value in reference + current):
        raise ValueError("histogram proportions cannot be negative")
    reference_total = sum(reference)
    current_total = sum(current)
    if reference_total <= 0 or current_total <= 0:
        raise ValueError("histogram totals must be positive")
    score = 0.0
    for reference_value, current_value in zip(reference, current, strict=True):
        expected = max(reference_value / reference_total, epsilon)
        observed = max(current_value / current_total, epsilon)
        score += (observed - expected) * math.log(observed / expected)
    return score


def monitoring_alerts(
    *,
    prediction_psi: float,
    feature_psi_max: float,
    error_rate: float,
    calibration_error: float | None,
    timeout_rate: float = 0.0,
    disagreement_rate: float | None = None,
    task_success_rate: float | None = None,
    queue_depth: int | None = None,
    queue_latency_p95_seconds: float | None = None,
    run_duration_p95_seconds: float | None = None,
    retry_rate: float | None = None,
    cpu_utilization_ratio: float | None = None,
    ram_utilization_ratio: float | None = None,
    gpu_utilization_ratio: float | None = None,
    vram_utilization_ratio: float | None = None,
    oom_rate: float | None = None,
    model_load_p95_seconds: float | None = None,
    model_load_failure_rate: float | None = None,
    cache_hit_rate: float | None = None,
    schema_violation_rate: float | None = None,
    missing_value_rate_delta: float | None = None,
    unseen_category_rate: float | None = None,
    delayed_label_metric_degradation: float | None = None,
    subgroup_metric_gap: float | None = None,
    causal_identification_failure_rate: float | None = None,
    causal_refutation_failure_rate: float | None = None,
    causal_sensitivity_failure_rate: float | None = None,
    agent_causal_guard_hit_rate: float | None = None,
    weight_hash_mismatch_rate: float | None = None,
    image_digest_mismatch: bool = False,
    license_catalog_drift: bool = False,
    prediction_psi_threshold: float = 0.2,
    feature_psi_threshold: float = 0.2,
    error_rate_threshold: float = 0.05,
    calibration_error_threshold: float = 0.1,
    timeout_rate_threshold: float = 0.02,
    disagreement_rate_threshold: float = 0.2,
    causal_failure_rate_threshold: float = 0.1,
    task_success_rate_threshold: float = 0.95,
    queue_depth_threshold: int = 100,
    queue_latency_p95_threshold: float = 300.0,
    run_duration_p95_threshold: float = 3600.0,
    retry_rate_threshold: float = 0.1,
    cpu_utilization_threshold: float = 0.9,
    ram_utilization_threshold: float = 0.9,
    gpu_utilization_threshold: float = 0.95,
    vram_utilization_threshold: float = 0.9,
    oom_rate_threshold: float = 0.0,
    model_load_p95_threshold: float = 60.0,
    model_load_failure_rate_threshold: float = 0.01,
    cache_hit_rate_threshold: float = 0.8,
    schema_violation_rate_threshold: float = 0.0,
    missing_value_rate_delta_threshold: float = 0.05,
    unseen_category_rate_threshold: float = 0.02,
    delayed_label_metric_degradation_threshold: float = 0.05,
    subgroup_metric_gap_threshold: float = 0.1,
    agent_causal_guard_hit_rate_threshold: float = 0.01,
    weight_hash_mismatch_rate_threshold: float = 0.0,
) -> list[MonitoringAlert]:
    upper_bound_checks: list[tuple[str, float, float]] = [
        ("PREDICTION_DRIFT", prediction_psi, prediction_psi_threshold),
        ("FEATURE_DRIFT", feature_psi_max, feature_psi_threshold),
        ("RUNTIME_ERROR_RATE", error_rate, error_rate_threshold),
        ("TIMEOUT_RATE", timeout_rate, timeout_rate_threshold),
    ]
    if calibration_error is not None:
        upper_bound_checks.append(("CALIBRATION_DRIFT", calibration_error, calibration_error_threshold))
    if disagreement_rate is not None:
        upper_bound_checks.append(
            ("CHAMPION_CHALLENGER_DISAGREEMENT", disagreement_rate, disagreement_rate_threshold)
        )
    optional_upper_bounds = (
        ("QUEUE_DEPTH", queue_depth, queue_depth_threshold),
        ("QUEUE_LATENCY_P95", queue_latency_p95_seconds, queue_latency_p95_threshold),
        ("RUN_DURATION_P95", run_duration_p95_seconds, run_duration_p95_threshold),
        ("RETRY_RATE", retry_rate, retry_rate_threshold),
        ("CPU_PRESSURE", cpu_utilization_ratio, cpu_utilization_threshold),
        ("RAM_PRESSURE", ram_utilization_ratio, ram_utilization_threshold),
        ("GPU_PRESSURE", gpu_utilization_ratio, gpu_utilization_threshold),
        ("VRAM_PRESSURE", vram_utilization_ratio, vram_utilization_threshold),
        ("OOM_RATE", oom_rate, oom_rate_threshold),
        ("MODEL_LOAD_LATENCY_P95", model_load_p95_seconds, model_load_p95_threshold),
        ("MODEL_LOAD_FAILURE_RATE", model_load_failure_rate, model_load_failure_rate_threshold),
        ("SCHEMA_VIOLATION_RATE", schema_violation_rate, schema_violation_rate_threshold),
        ("MISSING_VALUE_DRIFT", missing_value_rate_delta, missing_value_rate_delta_threshold),
        ("UNSEEN_CATEGORY_RATE", unseen_category_rate, unseen_category_rate_threshold),
        (
            "DELAYED_LABEL_METRIC_DEGRADATION",
            delayed_label_metric_degradation,
            delayed_label_metric_degradation_threshold,
        ),
        ("SUBGROUP_METRIC_GAP", subgroup_metric_gap, subgroup_metric_gap_threshold),
        (
            "CAUSAL_SENSITIVITY_FAILURE_RATE",
            causal_sensitivity_failure_rate,
            causal_failure_rate_threshold,
        ),
        (
            "AGENT_CAUSAL_GUARD_HIT_RATE",
            agent_causal_guard_hit_rate,
            agent_causal_guard_hit_rate_threshold,
        ),
        (
            "WEIGHT_HASH_MISMATCH_RATE",
            weight_hash_mismatch_rate,
            weight_hash_mismatch_rate_threshold,
        ),
    )
    upper_bound_checks.extend(
        (code, float(observed), float(threshold))
        for code, observed, threshold in optional_upper_bounds
        if observed is not None
    )
    if causal_identification_failure_rate is not None:
        upper_bound_checks.append(
            (
                "CAUSAL_IDENTIFICATION_FAILURE_RATE",
                causal_identification_failure_rate,
                causal_failure_rate_threshold,
            )
        )
    if causal_refutation_failure_rate is not None:
        upper_bound_checks.append(
            (
                "CAUSAL_REFUTATION_FAILURE_RATE",
                causal_refutation_failure_rate,
                causal_failure_rate_threshold,
            )
        )
    alerts = [
        MonitoringAlert(code=code, severity="critical", observed=observed, threshold=threshold)
        for code, observed, threshold in upper_bound_checks
        if observed > threshold
    ]
    lower_bound_checks = (
        ("TASK_SUCCESS_RATE", task_success_rate, task_success_rate_threshold),
        ("CACHE_HIT_RATE", cache_hit_rate, cache_hit_rate_threshold),
    )
    alerts.extend(
        MonitoringAlert(
            code=code,
            severity="critical",
            observed=float(observed),
            threshold=threshold,
        )
        for code, observed, threshold in lower_bound_checks
        if observed is not None and observed < threshold
    )
    for code, detected in (
        ("IMAGE_DIGEST_MISMATCH", image_digest_mismatch),
        ("LICENSE_CATALOG_DRIFT", license_catalog_drift),
    ):
        if detected:
            alerts.append(
                MonitoringAlert(code=code, severity="critical", observed=1.0, threshold=0.0)
            )
    return alerts
