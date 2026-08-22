import pytest

from app.modeling.monitoring import monitoring_alerts, population_stability_index


def test_population_stability_index_detects_distribution_shift() -> None:
    stable = population_stability_index([50, 50], [49, 51])
    shifted = population_stability_index([50, 50], [90, 10])
    assert stable < 0.01
    assert shifted > 0.2


def test_monitoring_alerts_fail_on_governed_thresholds() -> None:
    alerts = monitoring_alerts(
        prediction_psi=0.3,
        feature_psi_max=0.1,
        error_rate=0.06,
        calibration_error=None,
    )
    assert {alert.code for alert in alerts} == {"PREDICTION_DRIFT", "RUNTIME_ERROR_RATE"}


def test_population_stability_index_rejects_misaligned_input() -> None:
    with pytest.raises(ValueError, match="aligned"):
        population_stability_index([1], [1, 2])


def test_operational_and_causal_failure_rates_trigger_critical_alerts() -> None:
    alerts = monitoring_alerts(
        prediction_psi=0,
        feature_psi_max=0,
        error_rate=0,
        calibration_error=None,
        timeout_rate=0.03,
        disagreement_rate=0.3,
        causal_identification_failure_rate=0.2,
        causal_refutation_failure_rate=0.2,
    )
    assert {alert.code for alert in alerts} == {
        "TIMEOUT_RATE",
        "CHAMPION_CHALLENGER_DISAGREEMENT",
        "CAUSAL_IDENTIFICATION_FAILURE_RATE",
        "CAUSAL_REFUTATION_FAILURE_RATE",
    }


def test_monitoring_covers_runtime_resource_data_outcome_agent_and_supply_chain() -> None:
    alerts = monitoring_alerts(
        prediction_psi=0,
        feature_psi_max=0,
        error_rate=0,
        calibration_error=None,
        task_success_rate=0.9,
        queue_depth=101,
        queue_latency_p95_seconds=301,
        run_duration_p95_seconds=3601,
        retry_rate=0.11,
        cpu_utilization_ratio=0.91,
        ram_utilization_ratio=0.91,
        gpu_utilization_ratio=0.96,
        vram_utilization_ratio=0.91,
        oom_rate=0.01,
        model_load_p95_seconds=61,
        model_load_failure_rate=0.02,
        cache_hit_rate=0.7,
        schema_violation_rate=0.01,
        missing_value_rate_delta=0.06,
        unseen_category_rate=0.03,
        delayed_label_metric_degradation=0.06,
        subgroup_metric_gap=0.11,
        causal_sensitivity_failure_rate=0.11,
        agent_causal_guard_hit_rate=0.02,
        weight_hash_mismatch_rate=0.01,
        image_digest_mismatch=True,
        license_catalog_drift=True,
    )
    assert {alert.code for alert in alerts} == {
        "TASK_SUCCESS_RATE",
        "QUEUE_DEPTH",
        "QUEUE_LATENCY_P95",
        "RUN_DURATION_P95",
        "RETRY_RATE",
        "CPU_PRESSURE",
        "RAM_PRESSURE",
        "GPU_PRESSURE",
        "VRAM_PRESSURE",
        "OOM_RATE",
        "MODEL_LOAD_LATENCY_P95",
        "MODEL_LOAD_FAILURE_RATE",
        "CACHE_HIT_RATE",
        "SCHEMA_VIOLATION_RATE",
        "MISSING_VALUE_DRIFT",
        "UNSEEN_CATEGORY_RATE",
        "DELAYED_LABEL_METRIC_DEGRADATION",
        "SUBGROUP_METRIC_GAP",
        "CAUSAL_SENSITIVITY_FAILURE_RATE",
        "AGENT_CAUSAL_GUARD_HIT_RATE",
        "WEIGHT_HASH_MISMATCH_RATE",
        "IMAGE_DIGEST_MISMATCH",
        "LICENSE_CATALOG_DRIFT",
    }
