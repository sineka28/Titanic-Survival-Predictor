"""Automated verification tests for the upgraded Titanic Survival Analytics app."""

from __future__ import annotations

import hashlib
import math
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import pytest
from streamlit.testing.v1 import AppTest

from src.charts import (
    create_class_distribution_chart,
    create_confusion_matrix_chart,
    create_feature_importance_chart,
    create_leaf_probability_chart,
    create_roc_curve_chart,
    create_survival_gauge,
)
from src.config import ACTIVE_PAGE_KEY, FEATURES, MODEL_PATH
from src.history import (
    append_prediction,
    clear_history,
    export_history_csv,
    get_history_dataframe,
    summarize_history,
)
from src.model_service import (
    ModelLoadError,
    ValidationError,
    evaluate_labeled_csv,
    extract_feature_importance_df,
    extract_leaf_dataframe,
    extract_model_metadata,
    extract_tree_rules,
    load_model_bundle,
    predict_passenger,
    validate_passenger_inputs,
)

EXPECTED_MODEL_SHA256 = "F499B43B1FF6B473FCA06D3D9A991F72909D7C4451C1CBD9D5ADF62DC12D693E"


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def test_model_file_untouched_and_preserved():
    assert MODEL_PATH.exists()
    assert _sha256_file(MODEL_PATH) == EXPECTED_MODEL_SHA256


def test_load_model_bundle_and_missing_error(tmp_path: Path):
    bundle = load_model_bundle(MODEL_PATH)
    assert bundle.sklearn_version == "1.9.1"
    assert list(bundle.model.feature_names_in_) == FEATURES
    assert FEATURES == ["pclass", "sex", "age", "fare"]

    with pytest.raises(ModelLoadError):
        load_model_bundle(tmp_path / "does_not_exist.joblib")


@pytest.mark.parametrize(
    ("pclass", "sex", "age", "fare"),
    [
        (1, "Female", 25.0, 100.0),
        (2, "Female", 30.0, 20.0),
        (3, "Male", 22.0, 7.25),
        (1, "Male", 50.0, 50.0),
        (3, "Female", 4.0, 12.5),
    ],
)
def test_prediction_parity_with_original_model(pclass: int, sex: str, age: float, fare: float):
    raw_model = joblib.load(MODEL_PATH)
    expected_df = pd.DataFrame(
        [[pclass, 1 if sex == "Female" else 0, age, fare]],
        columns=["pclass", "sex", "age", "fare"],
    )
    expected_pred = int(raw_model.predict(expected_df)[0])
    expected_prob = float(raw_model.predict_proba(expected_df)[0][1])

    result = predict_passenger(raw_model, pclass, sex, age, fare)
    assert result.prediction == expected_pred
    assert math.isclose(result.survival_probability, expected_prob, rel_tol=1e-12, abs_tol=1e-12)
    assert math.isclose(
        result.survival_probability + result.non_survival_probability,
        1.0,
        rel_tol=1e-12,
        abs_tol=1e-12,
    )
    assert result.leaf_id >= 0
    assert result.leaf_samples > 0
    assert len(result.decision_steps) >= 1


@pytest.mark.parametrize(
    "bad_args",
    [
        (0, "Female", 30, 30),
        (4, "Male", 30, 30),
        (True, "Female", 30, 30),
        (1, "Unknown", 30, 30),
        (1, "Female", 0, 30),
        (1, "Female", 150, 30),
        (1, "Female", float("nan"), 30),
        (1, "Female", 30, -5),
        (1, "Female", 30, 9999),
        (1, "Female", 30, float("inf")),
    ],
)
def test_validate_passenger_inputs_rejects_invalid(bad_args):
    with pytest.raises(ValidationError):
        validate_passenger_inputs(*bad_args)


def test_model_metadata_and_analytics_extractors():
    bundle = load_model_bundle(MODEL_PATH)
    meta = extract_model_metadata(bundle)
    assert meta["model_type"] == "DecisionTreeClassifier"
    assert meta["training_samples"] == 571
    assert meta["training_not_survived"] + meta["training_survived"] == 571
    assert meta["depth"] == 4
    assert meta["n_leaves"] == 16
    assert meta["node_count"] == 31

    imp_df = extract_feature_importance_df(bundle.model)
    assert len(imp_df) == 4
    assert math.isclose(float(imp_df["importance"].sum()), 1.0, rel_tol=1e-9, abs_tol=1e-9)
    assert imp_df.iloc[0]["feature"] == "sex"

    leaf_df = extract_leaf_dataframe(bundle.model)
    assert len(leaf_df) == 16
    assert int(leaf_df["samples"].sum()) == 571

    rules = extract_tree_rules(bundle.model)
    assert "sex" in rules and "pclass" in rules


def test_session_history_and_csv_formula_sanitization():
    bundle = load_model_bundle(MODEL_PATH)
    state: dict = {}

    res1 = predict_passenger(bundle.model, 1, "Female", 28, 120.0)
    res2 = predict_passenger(bundle.model, 3, "Male", 24, 7.5)
    append_prediction(state, res1, passenger_label="=HYPERLINK('http://evil')")
    append_prediction(state, res2, passenger_label="Passenger B")

    df = get_history_dataframe(state)
    assert len(df) == 2

    summary = summarize_history(df)
    assert summary["total"] == 2
    assert summary["survived_count"] + summary["not_survived_count"] == 2

    csv_text = export_history_csv(df).decode("utf-8")
    assert "Timestamp (UTC)" in csv_text
    assert "'=HYPERLINK" in csv_text

    clear_history(state)
    assert get_history_dataframe(state).empty


def test_evaluate_labeled_csv_verified_and_validation_errors():
    bundle = load_model_bundle(MODEL_PATH)
    raw = pd.DataFrame(
        {
            "Pclass": [1, 3, 2, 1, 3, 2],
            "Sex": ["female", "male", "female", "male", "male", "female"],
            "Age": [29.0, 22.0, 31.0, 45.0, np.nan, 18.0],
            "Fare": [100.0, 7.25, 25.0, 50.0, 8.05, 19.0],
            "Survived": [1, 0, 1, 0, 0, 1],
        }
    )
    ev = evaluate_labeled_csv(bundle.model, raw)
    assert ev.n_samples == 5
    assert ev.dropped_rows == 1
    assert ev.confusion_matrix.shape == (2, 2)
    assert int(ev.confusion_matrix.sum()) == 5
    assert 0.0 <= ev.accuracy <= 1.0
    assert 0.0 <= ev.precision <= 1.0
    assert 0.0 <= ev.recall <= 1.0
    assert 0.0 <= ev.f1 <= 1.0
    assert ev.roc_auc is not None

    with pytest.raises(ValidationError):
        evaluate_labeled_csv(bundle.model, pd.DataFrame({"pclass": [1]}))

    with pytest.raises(ValidationError):
        evaluate_labeled_csv(bundle.model, pd.DataFrame())


def test_plotly_charts_build_cleanly():
    bundle = load_model_bundle(MODEL_PATH)
    imp_df = extract_feature_importance_df(bundle.model)
    leaf_df = extract_leaf_dataframe(bundle.model)

    figs = [
        create_survival_gauge(0.73),
        create_class_distribution_chart(339, 232),
        create_feature_importance_chart(imp_df),
        create_leaf_probability_chart(leaf_df),
        create_confusion_matrix_chart(np.array([[20, 2], [1, 18]])),
        create_roc_curve_chart(np.array([0, 0.5, 1]), np.array([0, 0.8, 1]), 0.82),
    ]
    for fig in figs:
        assert isinstance(fig, go.Figure)
        assert fig.layout.paper_bgcolor == "#FFFFFF"
        assert fig.layout.plot_bgcolor == "#FFFFFF"

    # Confusion matrix uses adaptive white text on dark cells and dark text on light cells
    cm_fig = figs[4]
    ann_colors = {ann.text.split("</b>")[0].replace("<b>", ""): ann.font.color for ann in cm_fig.layout.annotations}
    assert ann_colors["20"] == "#FFFFFF"
    assert ann_colors["1"] == "#0F172A"


def test_streamlit_light_theme_config_locked():
    cfg_path = Path(__file__).resolve().parent.parent / ".streamlit" / "config.toml"
    assert cfg_path.exists()
    content = cfg_path.read_text(encoding="utf-8")
    assert 'base = "light"' in content
    assert 'textColor = "#0F172A"' in content
    assert 'backgroundColor = "#F8FAFC"' in content


def test_streamlit_apptest_all_pages_and_prediction_flow():
    app_path = str(Path(__file__).resolve().parent.parent / "app.py")

    for page in [
        "Dashboard",
        "Predict Survival",
        "Prediction History",
        "Model Analytics",
        "About & Disclaimer",
    ]:
        at = AppTest.from_file(app_path, default_timeout=15)
        at.session_state[ACTIVE_PAGE_KEY] = page
        at.run()
        assert not at.exception, f"Exception on page {page}: {at.exception}"

    # Verify full interactive prediction flow & history persistence
    at = AppTest.from_file(app_path, default_timeout=15)
    at.session_state[ACTIVE_PAGE_KEY] = "Predict Survival"
    at.run()
    assert not at.exception

    at.text_input[0].set_value("Smoke Test Passenger").run()
    at.button[0].click().run()
    assert not at.exception
    assert len(get_history_dataframe(at.session_state)) == 1
    assert get_history_dataframe(at.session_state).iloc[0]["passenger_label"] == "Smoke Test Passenger"
