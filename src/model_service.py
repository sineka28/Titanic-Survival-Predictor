"""Model loading, validation, prediction, analytics extraction, and CSV evaluation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import hashlib
import math
import warnings

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.tree import _tree, export_text

from src.config import (
    AGE_MAX,
    AGE_MIN,
    CLASS_LABELS,
    FARE_MAX,
    FARE_MIN,
    FEATURE_LABELS,
    FEATURES,
    MODEL_PATH,
    PCLASS_OPTIONS,
    SEX_ENCODING,
    SEX_OPTIONS,
)


class ModelLoadError(RuntimeError):
    """Raised when the trained model cannot be loaded safely."""


class ValidationError(ValueError):
    """Raised when passenger inputs or uploaded evaluation data fail validation."""


@dataclass(frozen=True)
class ModelBundle:
    """Loaded estimator plus non-sensitive compatibility metadata."""

    model: Any
    model_path: Path
    sha256_short: str
    sklearn_version: str
    version_warnings: tuple[str, ...]


@dataclass(frozen=True)
class DecisionStep:
    """One decision split along a passenger's traversal path."""

    node_id: int
    feature: str
    threshold: float
    passenger_value: float
    direction: str
    rule_text: str


@dataclass(frozen=True)
class PredictionResult:
    """Structured prediction output for a single passenger."""

    pclass: int
    sex_label: str
    sex_encoded: int
    age: float
    fare: float
    prediction: int
    prediction_label: str
    survival_probability: float
    non_survival_probability: float
    leaf_id: int
    leaf_samples: int
    decision_steps: tuple[DecisionStep, ...]


@dataclass(frozen=True)
class EvaluationResult:
    """Verified evaluation metrics computed from a user-supplied labeled CSV."""

    n_samples: int
    dropped_rows: int
    accuracy: float
    precision: float
    recall: float
    f1: float
    roc_auc: float | None
    confusion_matrix: np.ndarray
    fpr: np.ndarray | None
    tpr: np.ndarray | None
    class_distribution: dict[str, int]
    positive_label_note: str


def compute_sha256_short(path: Path, length: int = 12) -> str:
    """Return a short SHA-256 fingerprint of a file for integrity verification."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()[:length].upper()


def load_model_bundle(model_path: Path = MODEL_PATH) -> ModelBundle:
    """Load the preserved joblib model and verify feature compatibility."""
    resolved = Path(model_path)
    if not resolved.exists() or not resolved.is_file():
        raise ModelLoadError(
            "Model file `model.joblib` was not found in the application directory. "
            "Please restore the trained model file and reload the app."
        )

    captured: list[str] = []
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            model = joblib.load(resolved)
        for item in caught:
            captured.append(str(item.message))
    except Exception as exc:
        raise ModelLoadError(
            f"Unable to load `model.joblib`: {type(exc).__name__}. "
            "Verify that scikit-learn==1.9.1 and joblib are installed."
        ) from exc

    if not hasattr(model, "predict") or not hasattr(model, "predict_proba"):
        raise ModelLoadError(
            "Loaded object does not implement the required scikit-learn classifier interface."
        )

    feature_names = list(getattr(model, "feature_names_in_", FEATURES))
    if feature_names != FEATURES:
        raise ModelLoadError(
            f"Model feature order mismatch. Expected {FEATURES}, found {feature_names}."
        )

    return ModelBundle(
        model=model,
        model_path=resolved,
        sha256_short=compute_sha256_short(resolved),
        sklearn_version=sklearn.__version__,
        version_warnings=tuple(dict.fromkeys(captured)),
    )


def validate_passenger_inputs(
    pclass: Any,
    sex_label: Any,
    age: Any,
    fare: Any,
) -> tuple[int, str, int, float, float]:
    """Validate and normalize passenger inputs before calling the model."""
    try:
        pclass_int = int(pclass)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Ticket class must be 1, 2, or 3.") from exc
    if isinstance(pclass, bool) or pclass_int not in PCLASS_OPTIONS:
        raise ValidationError("Ticket class must be 1, 2, or 3.")

    if not isinstance(sex_label, str) or sex_label not in SEX_OPTIONS:
        raise ValidationError("Sex must be either 'Female' or 'Male'.")
    sex_encoded = SEX_ENCODING[sex_label]

    try:
        age_float = float(age)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Passenger age must be a valid number.") from exc
    if not math.isfinite(age_float) or age_float < AGE_MIN or age_float > AGE_MAX:
        raise ValidationError(
            f"Passenger age must be between {AGE_MIN:g} and {AGE_MAX:g} years."
        )

    try:
        fare_float = float(fare)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Ticket fare must be a valid number.") from exc
    if not math.isfinite(fare_float) or fare_float < FARE_MIN or fare_float > FARE_MAX:
        raise ValidationError(
            f"Ticket fare must be between £{FARE_MIN:g} and £{FARE_MAX:g}."
        )

    return pclass_int, sex_label, sex_encoded, round(age_float, 2), round(fare_float, 2)


def build_feature_dataframe(
    pclass: int,
    sex_encoded: int,
    age: float,
    fare: float,
) -> pd.DataFrame:
    """Create a single-row DataFrame preserving the exact model feature order."""
    return pd.DataFrame(
        [[pclass, sex_encoded, age, fare]],
        columns=FEATURES,
    )


def _format_rule(feature: str, threshold: float, went_left: bool) -> str:
    """Produce a human-readable split description for decision path views."""
    op = "≤" if went_left else ">"
    if feature == "sex":
        if went_left:
            return f"Sex is Male (encoded 0 ≤ {threshold:.2f})"
        return f"Sex is Female (encoded 1 > {threshold:.2f})"
    if feature == "pclass":
        return f"Ticket class {op} {threshold:.2f}"
    if feature == "age":
        return f"Age {op} {threshold:.2f} years"
    if feature == "fare":
        return f"Fare {op} £{threshold:.2f}"
    return f"{feature} {op} {threshold:.2f}"


def _trace_decision_path(model: Any, features_df: pd.DataFrame) -> tuple[int, int, tuple[DecisionStep, ...]]:
    """Extract the exact decision-tree path traversed for one input row."""
    if not hasattr(model, "tree_") or not hasattr(model, "decision_path"):
        return -1, 0, ()

    tree = model.tree_
    row = features_df.iloc[0]
    node_indicator = model.decision_path(features_df)
    leaf_id = int(model.apply(features_df)[0])
    leaf_samples = int(tree.n_node_samples[leaf_id])
    node_indices = node_indicator.indices[
        node_indicator.indptr[0] : node_indicator.indptr[1]
    ]

    steps: list[DecisionStep] = []
    for node_id in node_indices:
        node_idx = int(node_id)
        if node_idx == leaf_id:
            continue
        feature_idx = int(tree.feature[node_idx])
        if feature_idx == _tree.TREE_UNDEFINED:
            continue
        feature_name = FEATURES[feature_idx]
        threshold = float(tree.threshold[node_idx])
        value = float(row[feature_name])
        went_left = value <= threshold
        steps.append(
            DecisionStep(
                node_id=node_idx,
                feature=feature_name,
                threshold=threshold,
                passenger_value=value,
                direction="True (left)" if went_left else "False (right)",
                rule_text=_format_rule(feature_name, threshold, went_left),
            )
        )

    return leaf_id, leaf_samples, tuple(steps)


def predict_passenger(
    model: Any,
    pclass: Any,
    sex_label: Any,
    age: Any,
    fare: Any,
) -> PredictionResult:
    """Validate inputs, run prediction on model.joblib, and return full details."""
    pclass_int, sex_clean, sex_encoded, age_float, fare_float = validate_passenger_inputs(
        pclass=pclass,
        sex_label=sex_label,
        age=age,
        fare=fare,
    )
    frame = build_feature_dataframe(pclass_int, sex_encoded, age_float, fare_float)

    probabilities = model.predict_proba(frame)[0]
    classes = list(getattr(model, "classes_", [0, 1]))
    prob_map = {int(cls): float(prob) for cls, prob in zip(classes, probabilities)}
    survival_prob = prob_map.get(1, float(probabilities[-1]))
    non_survival_prob = prob_map.get(0, max(0.0, 1.0 - survival_prob))
    pred_class = int(model.predict(frame)[0])

    leaf_id, leaf_samples, steps = _trace_decision_path(model, frame)

    return PredictionResult(
        pclass=pclass_int,
        sex_label=sex_clean,
        sex_encoded=sex_encoded,
        age=age_float,
        fare=fare_float,
        prediction=pred_class,
        prediction_label=CLASS_LABELS.get(pred_class, str(pred_class)),
        survival_probability=survival_prob,
        non_survival_probability=non_survival_prob,
        leaf_id=leaf_id,
        leaf_samples=leaf_samples,
        decision_steps=steps,
    )


def extract_model_metadata(bundle: ModelBundle) -> dict[str, Any]:
    """Extract verified structural metadata directly from the loaded estimator."""
    model = bundle.model
    params = model.get_params() if hasattr(model, "get_params") else {}
    metadata: dict[str, Any] = {
        "model_type": type(model).__name__,
        "model_repr": repr(model),
        "features": list(getattr(model, "feature_names_in_", FEATURES)),
        "n_features": int(getattr(model, "n_features_in_", len(FEATURES))),
        "classes": [int(c) for c in getattr(model, "classes_", [0, 1])],
        "criterion": str(params.get("criterion", "gini")),
        "max_depth": params.get("max_depth"),
        "random_state": params.get("random_state"),
        "min_samples_split": params.get("min_samples_split"),
        "min_samples_leaf": params.get("min_samples_leaf"),
        "sklearn_runtime": bundle.sklearn_version,
        "sha256_short": bundle.sha256_short,
        "version_warnings": list(bundle.version_warnings),
    }

    if hasattr(model, "tree_"):
        tree = model.tree_
        root_samples = int(tree.n_node_samples[0])
        root_props = tree.value[0][0]
        total_prop = float(np.sum(root_props))
        if total_prop > 0 and total_prop <= 1.0001:
            class_counts = [int(round(float(p) * root_samples)) for p in root_props]
        else:
            class_counts = [int(round(float(p))) for p in root_props]
        metadata.update(
            {
                "node_count": int(tree.node_count),
                "depth": int(model.get_depth()),
                "n_leaves": int(model.get_n_leaves()),
                "training_samples": root_samples,
                "training_not_survived": class_counts[0] if len(class_counts) > 0 else 0,
                "training_survived": class_counts[1] if len(class_counts) > 1 else 0,
                "root_gini": float(tree.impurity[0]),
            }
        )

    return metadata


def extract_feature_importance_df(model: Any) -> pd.DataFrame:
    """Return a sorted DataFrame of verified Gini feature importances."""
    importances = getattr(model, "feature_importances_", None)
    if importances is None:
        return pd.DataFrame(columns=["feature", "label", "importance", "importance_pct"])

    df = pd.DataFrame(
        {
            "feature": FEATURES,
            "label": [FEATURE_LABELS[f] for f in FEATURES],
            "importance": [float(val) for val in importances],
            "importance_pct": [float(val) * 100.0 for val in importances],
        }
    )
    return df.sort_values("importance", ascending=False).reset_index(drop=True)


def _format_condition(feature: str, threshold: float, went_left: bool) -> str:
    """Compact rule fragment for summarizing leaf nodes."""
    if feature == "sex":
        return "Male" if went_left else "Female"
    op = "≤" if went_left else ">"
    if feature == "fare":
        return f"fare {op} £{threshold:.2f}"
    if feature == "age":
        return f"age {op} {threshold:.1f}"
    return f"{feature} {op} {threshold:.2f}"


def extract_leaf_dataframe(model: Any) -> pd.DataFrame:
    """Extract statistics and rule paths for every leaf in the decision tree."""
    if not hasattr(model, "tree_"):
        return pd.DataFrame()

    tree = model.tree_
    rows: list[dict[str, Any]] = []

    def walk(node_id: int, path_parts: list[str], depth: int) -> None:
        left = int(tree.children_left[node_id])
        right = int(tree.children_right[node_id])
        if left == _tree.TREE_LEAF and right == _tree.TREE_LEAF:
            n_samples = int(tree.n_node_samples[node_id])
            props = tree.value[node_id][0]
            total = float(np.sum(props))
            if total > 0:
                prob_not = float(props[0]) / total
                prob_surv = float(props[1]) / total if len(props) > 1 else 0.0
            else:
                prob_not, prob_surv = 0.0, 0.0
            pred = 1 if prob_surv >= prob_not else 0
            rows.append(
                {
                    "leaf_id": node_id,
                    "depth": depth,
                    "samples": n_samples,
                    "survival_prob": prob_surv,
                    "survival_pct": round(prob_surv * 100.0, 1),
                    "predicted_class": CLASS_LABELS[pred],
                    "gini_impurity": round(float(tree.impurity[node_id]), 4),
                    "rule_summary": " AND ".join(path_parts) if path_parts else "Root",
                }
            )
            return

        feature = FEATURES[int(tree.feature[node_id])]
        threshold = float(tree.threshold[node_id])
        walk(left, path_parts + [_format_condition(feature, threshold, True)], depth + 1)
        walk(right, path_parts + [_format_condition(feature, threshold, False)], depth + 1)

    walk(0, [], 0)
    return pd.DataFrame(rows).sort_values("survival_prob", ascending=False).reset_index(drop=True)


def extract_tree_rules(model: Any) -> str:
    """Return scikit-learn's exact text export of the decision tree."""
    if not hasattr(model, "tree_"):
        return "Tree structure is not available for this estimator."
    return export_text(model, feature_names=FEATURES, decimals=2, show_weights=False)


def _normalize_sex_series(series: pd.Series) -> pd.Series:
    """Map common Titanic sex representations to the model encoding (Female=1, Male=0)."""
    if pd.api.types.is_numeric_dtype(series):
        numeric = pd.to_numeric(series, errors="coerce")
        valid = numeric.where(numeric.isin([0, 1]))
        return valid

    cleaned = series.astype(str).str.strip().str.lower()
    mapping = {"female": 1, "f": 1, "1": 1, "1.0": 1, "male": 0, "m": 0, "0": 0, "0.0": 0}
    return cleaned.map(mapping)


def _find_column(col_lookup: dict[str, str], candidates: tuple[str, ...]) -> str | None:
    for candidate in candidates:
        if candidate in col_lookup:
            return col_lookup[candidate]
    return None


def evaluate_labeled_csv(model: Any, raw_df: pd.DataFrame) -> EvaluationResult:
    """Compute verified metrics and confusion matrix from a labeled Titanic CSV."""
    if raw_df is None or raw_df.empty:
        raise ValidationError("The uploaded CSV file is empty.")

    col_lookup = {str(col).strip().lower(): str(col) for col in raw_df.columns}

    pclass_col = _find_column(col_lookup, ("pclass", "ticket_class", "class"))
    sex_col = _find_column(col_lookup, ("sex", "gender"))
    age_col = _find_column(col_lookup, ("age",))
    fare_col = _find_column(col_lookup, ("fare", "ticket_fare"))
    target_col = _find_column(col_lookup, ("survived", "target", "label"))

    missing = []
    if pclass_col is None:
        missing.append("pclass")
    if sex_col is None:
        missing.append("sex")
    if age_col is None:
        missing.append("age")
    if fare_col is None:
        missing.append("fare")
    if target_col is None:
        missing.append("survived")

    if missing:
        raise ValidationError(
            "Missing required column(s): "
            + ", ".join(missing)
            + ". Expected columns: pclass, sex, age, fare, survived (case-insensitive)."
        )

    working = pd.DataFrame(
        {
            "pclass": pd.to_numeric(raw_df[pclass_col], errors="coerce"),
            "sex": _normalize_sex_series(raw_df[sex_col]),
            "age": pd.to_numeric(raw_df[age_col], errors="coerce"),
            "fare": pd.to_numeric(raw_df[fare_col], errors="coerce"),
            "survived": pd.to_numeric(raw_df[target_col], errors="coerce"),
        }
    )

    total_rows = len(working)
    cleaned = working.dropna(subset=[*FEATURES, "survived"]).copy()
    cleaned = cleaned[cleaned["survived"].isin([0, 1]) & cleaned["pclass"].isin([1, 2, 3])]
    dropped = total_rows - len(cleaned)

    if cleaned.empty:
        raise ValidationError(
            "No valid rows remained after removing missing or invalid values. "
            "Check that `pclass` is 1/2/3, `sex` is female/male (or 1/0), and `survived` is 0/1."
        )

    X_eval = cleaned[FEATURES].copy()
    X_eval["pclass"] = X_eval["pclass"].astype(int)
    X_eval["sex"] = X_eval["sex"].astype(int)
    y_true = cleaned["survived"].astype(int).to_numpy()

    y_pred = model.predict(X_eval)
    y_prob = model.predict_proba(X_eval)[:, 1]

    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    unique_classes = np.unique(y_true)
    if len(unique_classes) == 2:
        roc_auc: float | None = float(roc_auc_score(y_true, y_prob))
        fpr, tpr, _ = roc_curve(y_true, y_prob)
    else:
        roc_auc = None
        fpr, tpr = None, None

    return EvaluationResult(
        n_samples=int(len(cleaned)),
        dropped_rows=int(dropped),
        accuracy=float(accuracy_score(y_true, y_pred)),
        precision=float(precision_score(y_true, y_pred, zero_division=0)),
        recall=float(recall_score(y_true, y_pred, zero_division=0)),
        f1=float(f1_score(y_true, y_pred, zero_division=0)),
        roc_auc=roc_auc,
        confusion_matrix=cm,
        fpr=fpr,
        tpr=tpr,
        class_distribution={
            CLASS_LABELS[0]: int(np.sum(y_true == 0)),
            CLASS_LABELS[1]: int(np.sum(y_true == 1)),
        },
        positive_label_note="Positive class = 1 (Survived). Negative class = 0 (Not Survived).",
    )
