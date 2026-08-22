from __future__ import annotations

import hashlib
import json
import math
import subprocess
import uuid
import warnings
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from .contracts import (
    CAPABILITY_ORDER,
    CapabilityStatus,
    CausalDiagnostics,
    CausalEstimate,
    CausalEvidence,
    CausalIdentification,
    CausalProvenance,
    CausalStudyContract,
    GateEvidence,
    GovernanceRef,
    HumanReviewEvidence,
)
from .governance import GovernanceCatalog, GovernanceError, sha256_file


def load_causal_contract(path: Path) -> CausalStudyContract:
    return CausalStudyContract.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def relative_change(reference: float, candidate: float) -> float:
    denominator = max(abs(reference), 1e-12)
    return abs(candidate - reference) / denominator


def _resolve_snapshot(contract: CausalStudyContract, contract_path: Path) -> Path:
    if contract.snapshot_uri.startswith("file://"):
        snapshot = Path(contract.snapshot_uri[7:])
    elif "://" in contract.snapshot_uri:
        raise GovernanceError("causal snapshot must be a local immutable file URI")
    else:
        snapshot = contract_path.parent / contract.snapshot_uri
    snapshot = snapshot.resolve()
    if not snapshot.is_file():
        raise GovernanceError(f"causal snapshot is missing: {snapshot}")
    if sha256_file(snapshot) != contract.snapshot_sha256.removeprefix("sha256:"):
        raise GovernanceError("causal snapshot SHA-256 does not match its contract")
    return snapshot


def overlap_diagnostics(frame: Any, contract: CausalStudyContract, seed: int) -> dict[str, Any]:
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    covariates = contract.confounders + contract.effect_modifiers
    treatment = frame[contract.question.treatment]
    unique = sorted(treatment.dropna().unique().tolist())
    if unique != [0, 1]:
        raise GovernanceError("the production causal protocol currently requires binary treatment encoded as 0/1")
    estimator = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=2_000, random_state=seed),
    )
    propensity = estimator.fit(frame[covariates], treatment).predict_proba(frame[covariates])[:, 1]
    lower = contract.thresholds.minimum_propensity
    upper = contract.thresholds.maximum_propensity
    inside = (propensity >= lower) & (propensity <= upper)
    treated = propensity[treatment.to_numpy() == 1]
    control = propensity[treatment.to_numpy() == 0]
    return {
        "minimum_propensity": float(np.min(propensity)),
        "maximum_propensity": float(np.max(propensity)),
        "p01_propensity": float(np.quantile(propensity, 0.01)),
        "p99_propensity": float(np.quantile(propensity, 0.99)),
        "overlap_fraction": float(np.mean(inside)),
        "treated_count": int(len(treated)),
        "control_count": int(len(control)),
        "thresholds": {"lower": lower, "upper": upper},
        "passed": bool(np.mean(inside) >= contract.thresholds.minimum_overlap_fraction),
    }


def _dowhy_estimate(frame: Any, contract: CausalStudyContract) -> tuple[Any, Any, Any]:
    from dowhy import CausalModel

    model = CausalModel(
        data=frame,
        treatment=contract.question.treatment,
        outcome=contract.question.outcome,
        graph=contract.dag,
    )
    estimand = model.identify_effect(proceed_when_unidentifiable=False)
    estimate = model.estimate_effect(
        estimand,
        method_name="backdoor.linear_regression",
        test_significance=True,
        confidence_intervals=True,
    )
    return model, estimand, estimate


def _econml_cross_check(frame: Any, contract: CausalStudyContract, seed: int) -> dict[str, Any]:
    import numpy as np
    from econml.dml import LinearDML
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import LogisticRegression

    x = frame[contract.effect_modifiers].to_numpy()
    w = frame[contract.confounders].to_numpy()
    treatment = frame[contract.question.treatment].to_numpy()
    outcome = frame[contract.question.outcome].to_numpy()
    estimator = LinearDML(
        model_y=RandomForestRegressor(n_estimators=100, min_samples_leaf=10, n_jobs=1, random_state=seed),
        model_t=LogisticRegression(max_iter=2_000, random_state=seed),
        discrete_treatment=True,
        cv=3,
        random_state=seed,
    )
    estimator.fit(outcome, treatment, X=x, W=w, inference="statsmodels")
    value = float(estimator.ate(x))
    lower, upper = estimator.ate_interval(x, alpha=0.05)
    effects = np.asarray(estimator.effect(x), dtype=float)
    return {
        "method": "econml.LinearDML",
        "ate": value,
        "interval": [float(lower), float(upper)],
        "cate_p10": float(np.quantile(effects, 0.10)),
        "cate_p50": float(np.quantile(effects, 0.50)),
        "cate_p90": float(np.quantile(effects, 0.90)),
    }


def _confidence_interval(estimate: Any) -> tuple[float, float]:
    raw = estimate.get_confidence_intervals()
    if hasattr(raw, "to_numpy"):
        raw = raw.to_numpy()
    values = list(raw[0] if getattr(raw, "ndim", 1) > 1 else raw)
    return float(values[0]), float(values[1])


def _refute(
    model: Any,
    estimand: Any,
    estimate: Any,
    method: str,
    seed: int,
    **method_kwargs: Any,
) -> dict[str, Any]:
    kwargs: dict[str, Any] = {"random_seed": seed, "num_simulations": 10}
    if method == "data_subset_refuter":
        kwargs["subset_fraction"] = 0.8
    kwargs.update(method_kwargs)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=FutureWarning, module=r"dowhy\..*")
        result = model.refute_estimate(estimand, estimate, method_name=method, **kwargs)
    new_effect = float(result.new_effect)
    return {
        "method": method,
        "estimated_effect": float(estimate.value),
        "new_effect": new_effect,
        "relative_change": relative_change(float(estimate.value), new_effect),
    }


def _safe_refute(
    model: Any,
    estimand: Any,
    estimate: Any,
    method: str,
    seed: int,
    **method_kwargs: Any,
) -> dict[str, Any]:
    try:
        return _refute(model, estimand, estimate, method, seed, **method_kwargs)
    except Exception as exc:
        return {
            "method": method,
            "passed": False,
            "error": f"{type(exc).__name__}: {exc}",
        }


def _commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown-commit"


def _package_version(name: str) -> str:
    from importlib import metadata

    return metadata.version(name)


def run_causal_study(
    contract_path: Path,
    output_path: Path,
    *,
    environment_lock: Path,
    seed: int = 20260813,
    catalog: GovernanceCatalog | None = None,
) -> CausalEvidence:
    import pandas as pd

    catalog = catalog or GovernanceCatalog.default()
    dowhy_record = catalog.require_model_status("dowhy-linear", CapabilityStatus.license_allowed)
    component_statuses = [CapabilityStatus(str(dowhy_record["status"]))]
    if not environment_lock.is_file():
        raise GovernanceError(f"environment lock is missing: {environment_lock}")
    contract = load_causal_contract(contract_path)
    if contract.estimator_strategy == "dowhy_econml":
        econml_record = catalog.require_model_status(
            "econml-linear-dml", CapabilityStatus.license_allowed
        )
        component_statuses.append(CapabilityStatus(str(econml_record["status"])))
    capability_status = min(component_statuses, key=lambda item: CAPABILITY_ORDER[item])
    snapshot = _resolve_snapshot(contract, contract_path)
    frame = pd.read_csv(snapshot) if snapshot.suffix.lower() == ".csv" else pd.read_parquet(snapshot)
    required = {
        contract.question.treatment,
        contract.question.outcome,
        *contract.confounders,
        *contract.effect_modifiers,
    }
    missing = sorted(required - set(frame.columns))
    if missing:
        raise GovernanceError(f"causal snapshot is missing contracted columns: {missing}")
    if len(frame) != contract.row_count:
        raise GovernanceError(f"causal snapshot row count mismatch: {len(frame)} != {contract.row_count}")
    if frame[list(required)].isna().any().any():
        raise GovernanceError("causal protocol rejects missing treatment, outcome, or covariate values")

    overlap = overlap_diagnostics(frame, contract, seed)
    status = "rejected"
    identified = False
    estimate_payload = None
    diagnostics_payload = None
    limitations = [
        "Observational identification depends on the stated DAG and no-unmeasured-confounding assumption.",
        "Predictive feature importance and correlation are not causal evidence.",
    ]
    if len(frame) < contract.thresholds.minimum_sample_size:
        status = "insufficient_sample"
    elif not contract.temporal_order_confirmed:
        status = "temporal_order_invalid"
    elif not overlap["passed"]:
        status = "insufficient_overlap"
    else:
        try:
            model, estimand, estimate = _dowhy_estimate(frame, contract)
        except Exception as exc:
            status = "not_identified"
            limitations.append(f"Identification failed closed: {type(exc).__name__}: {exc}")
        else:
            identified = True
            interval = _confidence_interval(estimate)
            value = float(estimate.value)
            refutations = [
                _safe_refute(model, estimand, estimate, "placebo_treatment_refuter", seed),
                _safe_refute(model, estimand, estimate, "data_subset_refuter", seed),
                _safe_refute(model, estimand, estimate, "random_common_cause", seed),
            ]
            for item in refutations:
                if "error" in item:
                    continue
                if item["method"] == "placebo_treatment_refuter":
                    tolerance = max(0.05, abs(value) * contract.thresholds.maximum_refuter_relative_change)
                    item["null_tolerance"] = tolerance
                    item["passed"] = abs(item["new_effect"]) <= tolerance
                else:
                    item["passed"] = item["relative_change"] <= contract.thresholds.maximum_refuter_relative_change
            unobserved = _safe_refute(
                model,
                estimand,
                estimate,
                "add_unobserved_common_cause",
                seed,
                simulation_method="direct-simulation",
                confounders_effect_on_treatment="binary_flip",
                confounders_effect_on_outcome="linear",
                effect_strength_on_treatment=0.1,
                effect_strength_on_outcome=0.1,
                plotmethod="line",
            )
            unobserved["assumed_treatment_flip_probability"] = 0.1
            unobserved["assumed_outcome_effect_strength"] = 0.1
            if "error" not in unobserved:
                unobserved["passed"] = (
                    unobserved["relative_change"]
                    <= contract.thresholds.maximum_unobserved_confounder_relative_change
                )
            cross_check: dict[str, Any] | None = None
            if contract.estimator_strategy == "dowhy_econml":
                try:
                    cross_check = _econml_cross_check(frame, contract, seed)
                except Exception as exc:
                    cross_check = {"error": f"{type(exc).__name__}: {exc}"}
            sensitivity = {
                "method": (
                    "simulated unobserved common cause plus governed EconML cross-check"
                    if cross_check is not None
                    else "simulated unobserved common cause"
                ),
                "unobserved_common_cause": unobserved,
                "maximum_relative_change": (
                    contract.thresholds.maximum_unobserved_confounder_relative_change
                ),
                "passed": bool(unobserved.get("passed"))
                and (cross_check is None or "error" not in cross_check),
                "econml_cross_check": cross_check or {"status": "not_requested"},
            }
            if contract.known_effect_for_synthetic_validation is not None:
                sensitivity["known_effect"] = contract.known_effect_for_synthetic_validation
                sensitivity["absolute_error_to_known_effect"] = abs(
                    value - contract.known_effect_for_synthetic_validation
                )
            diagnostics_payload = CausalDiagnostics(
                overlap=overlap,
                refutations=refutations,
                sensitivity=sensitivity,
            )
            estimate_payload = CausalEstimate(
                method="dowhy.backdoor.linear_regression",
                value=value,
                unit="outcome units per treatment transition 0 to 1",
                interval=interval,
                sample_size=len(frame),
            )
            if cross_check is not None and "error" in cross_check:
                status = "failed"
            elif not all(bool(item["passed"]) for item in refutations):
                status = "graph_refutation_failed"
            elif not sensitivity["passed"]:
                status = "sensitivity_too_high"
            else:
                status = (
                    "accepted"
                    if CAPABILITY_ORDER[capability_status]
                    >= CAPABILITY_ORDER[CapabilityStatus.evaluation_approved]
                    else "rejected"
                )
                limitations.append("Technical checks passed, but human DAG review and GATE-03 are still required.")

    evidence = CausalEvidence(
        evidence_id=f"cev-{uuid.uuid4()}",
        status=status,
        governance=GovernanceRef(
            policy_revision=catalog.policy_revision,
            capability_status=capability_status,
            approval_id=f"catalog:{catalog.source_fingerprint()}",
        ),
        question=contract.question,
        identification=CausalIdentification(
            dag_revision=contract.dag_revision,
            strategy="backdoor adjustment",
            adjustment_set=contract.confounders,
            assumptions=[
                "consistency",
                "positivity",
                "conditional exchangeability given the adjustment set",
                "treatment precedes outcome",
            ],
            identified=identified,
        ),
        estimate=estimate_payload,
        diagnostics=diagnostics_payload,
        provenance=CausalProvenance(
            dataset_snapshot_hash=contract.snapshot_sha256,
            code_commit=_commit(),
            environment_lock_hash=sha256_file(environment_lock),
            dowhy_version=_package_version("dowhy"),
            econml_version=(
                _package_version("econml")
                if contract.estimator_strategy == "dowhy_econml"
                else None
            ),
            random_seed=seed,
        ),
        limitations=limitations,
        human_review=HumanReviewEvidence(status="pending"),
        gate=GateEvidence(gate_id="GATE-03", status="pending"),
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(evidence.model_dump_json(indent=2), encoding="utf-8")
    manifest = {
        "schema_version": "1.0",
        "generated_at": datetime.now(UTC).isoformat(),
        "study_id": contract.study_id,
        "evidence_sha256": hashlib.sha256(output_path.read_bytes()).hexdigest(),
    }
    output_path.with_suffix(output_path.suffix + ".manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return evidence
