from __future__ import annotations

from pathlib import Path
from typing import Any

from .contracts import CapabilityStatus, TaskType
from .governance import GovernanceCatalog, GovernanceError


CLASSIFICATION_TASKS = {TaskType.binary_classification, TaskType.multiclass_classification}


def _artifact_path(catalog: GovernanceCatalog, model_id: str, artifact_root: Path | None) -> Path:
    model = catalog.model(model_id)
    artifact_id = model.get("artifact_id")
    if not artifact_id:
        raise GovernanceError(f"model {model_id} has no governed artifact")
    if artifact_root is None:
        raise GovernanceError(f"artifact root is required for model {model_id}")
    record = catalog.artifact(str(artifact_id))
    path = artifact_root.resolve() / record.filename
    catalog.verify_artifact(
        record.artifact_id,
        path,
        CapabilityStatus(str(model["status"])),
    )
    return path


def build_estimator(
    model_id: str,
    task_type: TaskType,
    *,
    seed: int,
    catalog: GovernanceCatalog,
    artifact_root: Path | None = None,
    device: str = "cpu",
) -> Any:
    """Build an allowlisted estimator without ever allowing implicit weight downloads."""
    catalog.require_model_status(model_id, CapabilityStatus.license_allowed)
    supported = set(catalog.model(model_id).get("task_types") or [])
    if task_type.value not in supported:
        raise GovernanceError(f"model {model_id} does not support {task_type.value}")

    if model_id == "dummy-classifier":
        from sklearn.dummy import DummyClassifier

        return DummyClassifier(strategy="prior", random_state=seed)
    if model_id == "dummy-regressor":
        from sklearn.dummy import DummyRegressor

        return DummyRegressor(strategy="mean")
    if model_id == "logistic-regression":
        from sklearn.impute import SimpleImputer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler

        return make_pipeline(
            SimpleImputer(strategy="median"),
            StandardScaler(),
            LogisticRegression(max_iter=2_000, random_state=seed),
        )
    if model_id == "linear-regression":
        from sklearn.impute import SimpleImputer
        from sklearn.linear_model import LinearRegression
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler

        return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LinearRegression())
    if model_id == "hist-gradient-boosting":
        if task_type in CLASSIFICATION_TASKS:
            from sklearn.ensemble import HistGradientBoostingClassifier

            return HistGradientBoostingClassifier(random_state=seed)
        from sklearn.ensemble import HistGradientBoostingRegressor

        return HistGradientBoostingRegressor(random_state=seed)
    if model_id in {"xgboost-cpu", "xgboost-cpu-default"}:
        parameters = (
            {
                "n_estimators": 100,
                "max_depth": 6,
                "learning_rate": 0.3,
                "subsample": 1.0,
                "colsample_bytree": 1.0,
            }
            if model_id == "xgboost-cpu-default"
            else {
                "n_estimators": 300,
                "max_depth": 6,
                "learning_rate": 0.05,
                "subsample": 0.9,
                "colsample_bytree": 0.9,
            }
        )
        if task_type in CLASSIFICATION_TASKS:
            from xgboost import XGBClassifier

            objective = "binary:logistic" if task_type == TaskType.binary_classification else "multi:softprob"
            return XGBClassifier(
                objective=objective,
                n_jobs=1,
                random_state=seed,
                tree_method="hist",
                **parameters,
            )
        from xgboost import XGBRegressor

        return XGBRegressor(
            objective="reg:squarederror",
            n_jobs=1,
            random_state=seed,
            tree_method="hist",
            **parameters,
        )
    if model_id.startswith("tabicl-v2-"):
        model_path = _artifact_path(catalog, model_id, artifact_root)
        if task_type in CLASSIFICATION_TASKS:
            from tabicl import TabICLClassifier

            return TabICLClassifier(
                model_path=str(model_path),
                allow_auto_download=False,
                device=device,
                random_state=seed,
            )
        from tabicl import TabICLRegressor

        return TabICLRegressor(
            model_path=str(model_path),
            allow_auto_download=False,
            device=device,
            random_state=seed,
        )
    if model_id.startswith("tabdpt-v1-2-"):
        model_path = _artifact_path(catalog, model_id, artifact_root)
        if task_type in CLASSIFICATION_TASKS:
            from tabdpt import TabDPTClassifier

            return TabDPTClassifier(
                model_weight_path=str(model_path),
                device=device,
                use_flash=False,
                compile=False,
            )
        from tabdpt import TabDPTRegressor

        return TabDPTRegressor(
            model_weight_path=str(model_path),
            device=device,
            use_flash=False,
            compile=False,
        )
    raise GovernanceError(f"no estimator adapter exists for allowlisted model {model_id}")
