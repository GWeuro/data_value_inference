import pytest

from app.modeling.contracts import TaskType
from app.modeling.evaluation import (
    SplitResult,
    paired_block_bootstrap_interval,
    paired_bootstrap_interval,
    percentile_interval,
)


def test_paired_bootstrap_normalizes_lower_is_better_metrics() -> None:
    delta, interval = paired_bootstrap_interval(
        [0.8, 0.9, 1.0, 0.7, 0.8],
        [1.0, 1.1, 1.2, 0.9, 1.0],
        higher_is_better=False,
        samples=1_000,
    )
    assert delta == pytest.approx(0.2)
    assert interval[0] > 0


def test_percentile_interval_is_ordered_and_fail_closed_for_empty_input() -> None:
    assert percentile_interval([3, 1, 2]) == (1.0, 3.0)
    with pytest.raises(ValueError, match="no values"):
        percentile_interval([])


def test_paired_block_bootstrap_resamples_declared_units() -> None:
    np = pytest.importorskip("numpy")
    common = {
        "seed": 11,
        "calibration": {},
        "subgroups": [],
        "fit_time_ms": 1.0,
        "latency_ms": 1.0,
        "y_true": np.asarray([0.0, 0.0, 10.0, 10.0]),
        "probability": None,
        "block_keys": np.asarray(["entity-a", "entity-a", "entity-b", "entity-b"]),
    }
    challenger = SplitResult(primary=0.0, prediction=np.asarray([0.0, 0.0, 10.0, 10.0]), **common)
    baseline = SplitResult(primary=2.0, prediction=np.asarray([2.0, 2.0, 8.0, 8.0]), **common)

    delta, interval = paired_block_bootstrap_interval(
        [challenger],
        [baseline],
        task_type=TaskType.regression,
        primary_metric="mae",
        higher_is_better=False,
        samples=500,
    )
    assert delta == pytest.approx(2.0)
    assert interval[0] > 0
