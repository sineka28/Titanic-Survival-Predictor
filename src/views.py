"""Modular page views for the Titanic Survival Analytics Streamlit app."""

from __future__ import annotations

import html
from typing import Any

import pandas as pd
import streamlit as st

from src.charts import (
    create_class_distribution_chart,
    create_confusion_matrix_chart,
    create_feature_importance_chart,
    create_leaf_probability_chart,
    create_roc_curve_chart,
    create_survival_gauge,
)
from src.config import (
    ACTIVE_PAGE_KEY,
    AGE_DEFAULT,
    AGE_MAX,
    AGE_MIN,
    APP_SUBTITLE,
    APP_TITLE,
    FARE_DEFAULT,
    FARE_MAX,
    FARE_MIN,
    FEATURE_DESCRIPTIONS,
    FEATURES,
    MAX_UPLOAD_MB,
    PCLASS_LABELS,
    PCLASS_OPTIONS,
    SEX_OPTIONS,
)
from src.history import (
    append_prediction,
    clear_history,
    export_history_csv,
    get_history_dataframe,
    summarize_history,
)
from src.model_service import (
    ModelBundle,
    PredictionResult,
    ValidationError,
    evaluate_labeled_csv,
    extract_feature_importance_df,
    extract_leaf_dataframe,
    extract_model_metadata,
    extract_tree_rules,
    predict_passenger,
)

LAST_RESULT_KEY = "titanic_last_prediction_result"
LAST_LABEL_KEY = "titanic_last_prediction_label"


def _render_page_header(title: str, subtitle: str, eyebrow: str = "") -> None:
    eyebrow_html = (
        f'<div class="page-header-eyebrow">{html.escape(eyebrow)}</div>' if eyebrow else ""
    )
    st.markdown(
        f"""
        <div class="page-header">
            {eyebrow_html}
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_kpi_card(label: str, value: str, sub: str = "") -> None:
    sub_html = f'<div class="kpi-sub">{html.escape(sub)}</div>' if sub else ""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{html.escape(label)}</div>
            <div class="kpi-value">{html.escape(value)}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def _navigate_to(page_name: str) -> None:
    st.session_state[ACTIVE_PAGE_KEY] = page_name
    st.rerun()


def render_dashboard_view(bundle: ModelBundle) -> None:
    """Overview dashboard displaying verified model facts and session metrics."""
    meta = extract_model_metadata(bundle)
    history_df = get_history_dataframe(st.session_state)
    hist_summary = summarize_history(history_df)
    importance_df = extract_feature_importance_df(bundle.model)

    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="hero-eyebrow">Enterprise Analytics • Historical Titanic Dataset</div>
            <div class="hero-title">🚢 {html.escape(APP_TITLE)}</div>
            <p class="hero-subtitle">
                {html.escape(APP_SUBTITLE)}. Inspect verified properties extracted directly from the
                preserved <code>model.joblib</code> artifact, run real-time passenger survival estimates,
                and evaluate the classifier with your own labeled CSV data.
            </p>
            <div class="hero-meta-row">
                <span class="hero-meta-pill">Model: {html.escape(meta['model_type'])}</span>
                <span class="hero-meta-pill">scikit-learn {html.escape(meta['sklearn_runtime'])}</span>
                <span class="hero-meta-pill">4 Preserved Features</span>
                <span class="hero-meta-pill">Session-Only Privacy</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        _render_kpi_card(
            "Training Samples",
            f"{meta.get('training_samples', 0):,}",
            "Encoded in decision tree root",
        )
    with col2:
        _render_kpi_card(
            "Input Features",
            str(meta["n_features"]),
            ", ".join(meta["features"]),
        )
    with col3:
        _render_kpi_card(
            "Tree Complexity",
            f"Depth {meta.get('depth', meta.get('max_depth', '—'))}",
            f"{meta.get('n_leaves', '—')} leaves • {meta.get('node_count', '—')} nodes",
        )
    with col4:
        _render_kpi_card(
            "Session Predictions",
            str(hist_summary["total"]),
            (
                f"Avg survival: {hist_summary['avg_survival_pct']:.1f}%"
                if hist_summary["total"] > 0
                else "No predictions yet"
            ),
        )

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

    chart_left, chart_right = st.columns(2)
    with chart_left:
        with st.container(border=True):
            fig_dist = create_class_distribution_chart(
                meta.get("training_not_survived", 0),
                meta.get("training_survived", 0),
            )
            st.plotly_chart(fig_dist, width="stretch", config={"displayModeBar": False})
    with chart_right:
        with st.container(border=True):
            fig_imp = create_feature_importance_chart(importance_df)
            st.plotly_chart(fig_imp, width="stretch", config={"displayModeBar": False})

    st.markdown("### Quick Actions")
    q1, q2, q3 = st.columns(3)
    with q1:
        st.markdown(
            """
            <div class="info-card">
                <h3>🎯 Run a Prediction</h3>
                <p>Enter ticket class, sex, age, and fare to generate a survival probability gauge and exact decision-path explanation.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Predictor", type="primary", width="stretch", key="dash_go_predict"):
            _navigate_to("Predict Survival")
    with q2:
        st.markdown(
            """
            <div class="info-card">
                <h3>📊 Inspect Model Analytics</h3>
                <p>Explore all 16 decision leaves, inspect exact tree rules, or upload a labeled CSV for verified metrics & confusion matrix.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Model Analytics", width="stretch", key="dash_go_analytics"):
            _navigate_to("Model Analytics")
    with q3:
        st.markdown(
            """
            <div class="info-card">
                <h3>🧾 Export Session History</h3>
                <p>Review every prediction performed in your current session and export clean, spreadsheet-safe CSV reports anytime.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("View History", width="stretch", key="dash_go_history"):
            _navigate_to("Prediction History")

    st.markdown(
        """
        <div class="info-card">
            <h3>Model Feature Contract (Preserved)</h3>
            <p style="margin-bottom:0.6rem;">
                Predictions strictly preserve the original feature order required by <code>model.joblib</code>:
            </p>
            <span class="feature-chip">1. pclass (1, 2, 3)</span>
            <span class="feature-chip">2. sex (Female=1, Male=0)</span>
            <span class="feature-chip">3. age (years)</span>
            <span class="feature-chip">4. fare (£)</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_prediction_output(result: PredictionResult, passenger_label: str) -> None:
    """Render survival verdict, Plotly probability gauge, summary, and tree path."""
    is_survived = result.prediction == 1
    verdict_cls = "verdict-survived" if is_survived else "verdict-not-survived"
    verdict_icon = "✓" if is_survived else "✕"
    safe_label = html.escape(passenger_label or "Passenger")

    st.markdown(
        f"""
        <div class="verdict-card {verdict_cls}">
            <div class="verdict-label">Model Prediction • {safe_label}</div>
            <div class="verdict-title">{verdict_icon} {html.escape(result.prediction_label)}</div>
            <div class="verdict-sub">
                Survival likelihood: <strong>{result.survival_probability:.1%}</strong> &nbsp;|&nbsp;
                Non-survival likelihood: <strong>{result.non_survival_probability:.1%}</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.plotly_chart(
            create_survival_gauge(result.survival_probability),
            width="stretch",
            config={"displayModeBar": False},
        )

    st.markdown(
        f"""
        <div class="info-card">
            <h3>Passenger Input Summary</h3>
            <div class="summary-grid">
                <div class="summary-item">
                    <div class="summary-key">Ticket Class (pclass)</div>
                    <div class="summary-val">Class {result.pclass}</div>
                </div>
                <div class="summary-item">
                    <div class="summary-key">Sex (encoded)</div>
                    <div class="summary-val">{html.escape(result.sex_label)} ({result.sex_encoded})</div>
                </div>
                <div class="summary-item">
                    <div class="summary-key">Age (years)</div>
                    <div class="summary-val">{result.age:g} yrs</div>
                </div>
                <div class="summary-item">
                    <div class="summary-key">Ticket Fare (£)</div>
                    <div class="summary-val">£{result.fare:,.2f}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if result.decision_steps:
        steps_html = "".join(
            f"""
            <div class="step-row">
                <span class="step-num">{idx}</span>
                <span><strong>Node #{step.node_id}:</strong> {html.escape(step.rule_text)}</span>
            </div>
            """
            for idx, step in enumerate(result.decision_steps, start=1)
        )
        st.markdown(
            f"""
            <div class="info-card">
                <h3>Decision Tree Path (Leaf #{result.leaf_id} • {result.leaf_samples} training samples)</h3>
                <p style="margin-bottom:0.65rem;">
                    Exact sequence of splits evaluated by the preserved decision tree for this passenger:
                </p>
                {steps_html}
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_predict_view(bundle: ModelBundle) -> None:
    """Interactive passenger survival prediction page."""
    _render_page_header(
        "Predict Passenger Survival",
        "Enter passenger characteristics to compute survival probability using the preserved decision tree model.",
        eyebrow="Prediction Workspace",
    )

    input_col, output_col = st.columns([1.0, 1.18], gap="large")

    with input_col:
        with st.container(border=True):
            st.markdown("#### Passenger Details")
            st.caption("Feature order submitted to model: `pclass`, `sex`, `age`, `fare`")

            with st.form("passenger_prediction_form", clear_on_submit=False):
                passenger_label = st.text_input(
                    "Passenger Label (Optional)",
                    placeholder="e.g., 1st Class Adult Female",
                    max_chars=60,
                    help="Used only to identify this entry in your current session history.",
                )

                pclass = st.selectbox(
                    "Ticket Class",
                    options=PCLASS_OPTIONS,
                    format_func=lambda x: PCLASS_LABELS[x],
                    index=0,
                    help=FEATURE_DESCRIPTIONS["pclass"],
                )

                sex = st.radio(
                    "Sex",
                    options=SEX_OPTIONS,
                    horizontal=True,
                    help=FEATURE_DESCRIPTIONS["sex"],
                )

                age = st.number_input(
                    "Passenger Age (years)",
                    min_value=float(AGE_MIN),
                    max_value=float(AGE_MAX),
                    value=float(AGE_DEFAULT),
                    step=1.0,
                    format="%.1f",
                    help=FEATURE_DESCRIPTIONS["age"],
                )

                fare = st.number_input(
                    "Ticket Fare (£)",
                    min_value=float(FARE_MIN),
                    max_value=float(FARE_MAX),
                    value=float(FARE_DEFAULT),
                    step=1.0,
                    format="%.2f",
                    help=FEATURE_DESCRIPTIONS["fare"],
                )

                submitted = st.form_submit_button(
                    "Estimate Survival Probability",
                    type="primary",
                    width="stretch",
                )

            if submitted:
                try:
                    result = predict_passenger(
                        model=bundle.model,
                        pclass=pclass,
                        sex_label=sex,
                        age=age,
                        fare=fare,
                    )
                    record = append_prediction(
                        st.session_state,
                        result,
                        passenger_label=passenger_label,
                    )
                    st.session_state[LAST_RESULT_KEY] = result
                    st.session_state[LAST_LABEL_KEY] = record["passenger_label"]
                    st.success(f"Prediction saved to session history as '{record['passenger_label']}'.")
                except ValidationError as exc:
                    st.error(f"Invalid input: {exc}")
                except Exception:
                    st.error(
                        "An unexpected error occurred while running the model. "
                        "Please verify your input values and try again."
                    )

        st.caption(
            "All predictions are stored strictly inside your active browser session and are never transmitted externally."
        )

    with output_col:
        last_result: PredictionResult | None = st.session_state.get(LAST_RESULT_KEY)
        last_label: str = st.session_state.get(LAST_LABEL_KEY, "Passenger")
        if last_result is not None:
            _render_prediction_output(last_result, last_label)
        else:
            st.markdown(
                """
                <div class="info-card" style="text-align:center; padding: 3rem 1.75rem;">
                    <div style="font-size:2.4rem; margin-bottom:0.65rem;">🧭</div>
                    <h3>Ready to Predict</h3>
                    <p>
                        Fill out the passenger form and click <strong>Estimate Survival Probability</strong>
                        to view the interactive probability gauge, passenger summary, and exact decision-tree path.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_history_view() -> None:
    """Session prediction history table, summary metrics, and CSV export."""
    _render_page_header(
        "Prediction History",
        "Inspect, filter, and export every survival prediction made during your current session.",
        eyebrow="Session Logs",
    )

    df = get_history_dataframe(st.session_state)
    summary = summarize_history(df)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        _render_kpi_card("Total Predictions", str(summary["total"]), "In current session")
    with k2:
        _render_kpi_card("Predicted Survived", str(summary["survived_count"]), "Class = 1")
    with k3:
        _render_kpi_card("Predicted Not Survived", str(summary["not_survived_count"]), "Class = 0")
    with k4:
        avg_text = f"{summary['avg_survival_pct']:.1f}%" if summary["total"] > 0 else "—"
        _render_kpi_card("Avg Survival Prob.", avg_text, "Across session entries")

    if df.empty:
        st.markdown(
            """
            <div class="info-card" style="text-align:center; padding: 2.75rem 1.5rem; margin-top:0.5rem;">
                <div style="font-size:2.2rem; margin-bottom:0.5rem;">🗂️</div>
                <h3>No Predictions Recorded Yet</h3>
                <p>Run a passenger prediction to populate your session history and enable CSV downloads.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Go to Predictor", type="primary", key="hist_go_predict"):
            _navigate_to("Predict Survival")
        return

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

    f1, f2, f3 = st.columns([1.2, 1.0, 1.0])
    with f1:
        filter_pred = st.selectbox(
            "Filter by Prediction",
            options=["All", "Survived", "Not Survived"],
            index=0,
        )
    with f2:
        csv_bytes = export_history_csv(df)
        st.markdown("<div style='height:1.72rem'></div>", unsafe_allow_html=True)
        st.download_button(
            label="⬇ Download History (CSV)",
            data=csv_bytes,
            file_name="titanic_prediction_history.csv",
            mime="text/csv",
            type="primary",
            width="stretch",
        )
    with f3:
        st.markdown("<div style='height:1.72rem'></div>", unsafe_allow_html=True)
        if st.button("🗑 Clear Session History", width="stretch"):
            clear_history(st.session_state)
            st.session_state.pop(LAST_RESULT_KEY, None)
            st.session_state.pop(LAST_LABEL_KEY, None)
            st.rerun()

    filtered = df if filter_pred == "All" else df[df["prediction"] == filter_pred]
    display_df = filtered.rename(
        columns={
            "timestamp_utc": "Timestamp (UTC)",
            "passenger_label": "Passenger",
            "pclass": "Class",
            "sex": "Sex",
            "age": "Age",
            "fare": "Fare (£)",
            "prediction": "Prediction",
            "survival_probability": "Survival %",
            "non_survival_probability": "Non-Survival %",
            "leaf_id": "Leaf #",
        }
    )

    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
        column_config={
            "Survival %": st.column_config.ProgressColumn(
                "Survival %",
                min_value=0,
                max_value=100,
                format="%.1f%%",
            ),
            "Fare (£)": st.column_config.NumberColumn("Fare (£)", format="£%.2f"),
            "Age": st.column_config.NumberColumn("Age", format="%.1f"),
        },
    )
    st.caption(f"Showing {len(filtered)} of {len(df)} session record(s). CSV download exports the complete session history.")


def _render_evaluation_section(bundle: ModelBundle) -> None:
    """Upload a labeled CSV to compute strictly verified metrics and confusion matrix."""
    st.markdown(
        """
        <div class="notice-amber">
            <strong>Verified Metrics Policy:</strong> No held-out test dataset is bundled in this workspace,
            so no hardcoded accuracy, F1, or confusion matrix numbers are displayed.
            Upload a labeled CSV file below to compute live, verified evaluation metrics directly against
            <code>model.joblib</code>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded = st.file_uploader(
        "Upload Labeled Titanic CSV (max 10 MB)",
        type=["csv"],
        help="Required columns (case-insensitive): pclass, sex, age, fare, survived.",
    )

    if uploaded is None:
        st.markdown(
            """
            <div class="info-card">
                <h3>Expected CSV Format</h3>
                <p>
                    Include these columns (case-insensitive): <code>pclass</code> (1–3),
                    <code>sex</code> (female/male or 1/0), <code>age</code> (numeric),
                    <code>fare</code> (numeric), and <code>survived</code> (0 or 1).
                    Note: If you upload the original training CSV, metrics will reflect in-sample
                    performance rather than an unseen holdout set.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    file_size_mb = uploaded.size / (1024 * 1024)
    if file_size_mb > MAX_UPLOAD_MB:
        st.error(f"Uploaded file is {file_size_mb:.1f} MB, which exceeds the {MAX_UPLOAD_MB} MB limit.")
        return

    try:
        raw_df = pd.read_csv(uploaded)
        eval_res = evaluate_labeled_csv(bundle.model, raw_df)
    except ValidationError as exc:
        st.error(str(exc))
        return
    except Exception:
        st.error("Unable to parse the uploaded CSV file. Please verify it is valid UTF-8 CSV data.")
        return

    st.success(
        f"Evaluated **{eval_res.n_samples:,}** valid row(s)"
        + (f" ({eval_res.dropped_rows:,} row(s) skipped due to missing/invalid values)." if eval_res.dropped_rows else ".")
    )

    m1, m2, m3, m4, m5 = st.columns(5)
    with m1:
        _render_kpi_card("Accuracy", f"{eval_res.accuracy:.1%}", f"n = {eval_res.n_samples:,}")
    with m2:
        _render_kpi_card("Precision", f"{eval_res.precision:.1%}", "Positive class (1)")
    with m3:
        _render_kpi_card("Recall", f"{eval_res.recall:.1%}", "Positive class (1)")
    with m4:
        _render_kpi_card("F1 Score", f"{eval_res.f1:.1%}", "Harmonic mean")
    with m5:
        auc_display = f"{eval_res.roc_auc:.3f}" if eval_res.roc_auc is not None else "N/A"
        _render_kpi_card("ROC-AUC", auc_display, "Requires both classes")

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.plotly_chart(
                create_confusion_matrix_chart(eval_res.confusion_matrix),
                width="stretch",
                config={"displayModeBar": False},
            )
    with c2:
        with st.container(border=True):
            if eval_res.fpr is not None and eval_res.tpr is not None and eval_res.roc_auc is not None:
                st.plotly_chart(
                    create_roc_curve_chart(eval_res.fpr, eval_res.tpr, eval_res.roc_auc),
                    width="stretch",
                    config={"displayModeBar": False},
                )
            else:
                st.info("ROC Curve requires both class 0 and class 1 labels in the uploaded CSV.")

    st.caption(
        f"{eval_res.positive_label_note} "
        f"Uploaded class distribution — Not Survived: {eval_res.class_distribution['Not Survived']}, "
        f"Survived: {eval_res.class_distribution['Survived']}."
    )


def render_analytics_view(bundle: ModelBundle) -> None:
    """Model analytics dashboard: feature importance, tree leaves, rules & evaluation."""
    _render_page_header(
        "Model Analytics",
        "Verified structural analytics extracted directly from model.joblib, plus live CSV evaluation.",
        eyebrow="Model Intelligence",
    )

    tab_imp, tab_tree, tab_eval = st.tabs(
        ["Feature Importance", "Decision Tree Structure", "Performance & Confusion Matrix"]
    )

    with tab_imp:
        importance_df = extract_feature_importance_df(bundle.model)
        left, right = st.columns([1.3, 1.0])
        with left:
            with st.container(border=True):
                st.plotly_chart(
                    create_feature_importance_chart(importance_df),
                    width="stretch",
                    config={"displayModeBar": False},
                )
        with right:
            st.markdown(
                """
                <div class="info-card">
                    <h3>Importance Breakdown</h3>
                    <p>Gini importance measures how much each feature reduces node impurity across all tree splits. Higher values indicate stronger predictive influence inside this fitted tree.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            table_df = importance_df[["feature", "importance", "importance_pct"]].rename(
                columns={
                    "feature": "Feature",
                    "importance": "Raw Score",
                    "importance_pct": "Share (%)",
                }
            )
            st.dataframe(
                table_df,
                width="stretch",
                hide_index=True,
                column_config={
                    "Raw Score": st.column_config.NumberColumn("Raw Score", format="%.4f"),
                    "Share (%)": st.column_config.ProgressColumn(
                        "Share (%)", min_value=0, max_value=100, format="%.2f%%"
                    ),
                },
            )

    with tab_tree:
        leaf_df = extract_leaf_dataframe(bundle.model)
        if not leaf_df.empty:
            with st.container(border=True):
                st.plotly_chart(
                    create_leaf_probability_chart(leaf_df),
                    width="stretch",
                    config={"displayModeBar": False},
                )

            st.markdown("#### All Decision Leaves")
            st.dataframe(
                leaf_df[
                    ["leaf_id", "depth", "samples", "survival_pct", "predicted_class", "gini_impurity", "rule_summary"]
                ].rename(
                    columns={
                        "leaf_id": "Leaf #",
                        "depth": "Depth",
                        "samples": "Samples",
                        "survival_pct": "Survival %",
                        "predicted_class": "Prediction",
                        "gini_impurity": "Gini",
                        "rule_summary": "Decision Rule Path",
                    }
                ),
                width="stretch",
                hide_index=True,
            )
        with st.expander("View Raw Decision Tree Rules (scikit-learn export_text)"):
            st.code(extract_tree_rules(bundle.model), language="text")

    with tab_eval:
        _render_evaluation_section(bundle)


def render_about_view(bundle: ModelBundle) -> None:
    """Model documentation, compatibility notes, privacy details, and disclaimer."""
    _render_page_header(
        "About the Model & Disclaimer",
        "Architecture, compatibility verification, data handling, and educational usage notes.",
        eyebrow="Governance & Documentation",
    )

    meta = extract_model_metadata(bundle)

    training_samples_display = (
        f"{meta['training_samples']:,}" if "training_samples" in meta else "—"
    )
    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown(
            f"""
            <div class="info-card">
                <h3>Preserved Estimator Details</h3>
                <div class="spec-row"><span class="spec-key">Estimator</span><span class="spec-val"><code>{html.escape(meta['model_type'])}</code></span></div>
                <div class="spec-row"><span class="spec-key">Hyperparameters</span><span class="spec-val"><code>{html.escape(meta['model_repr'])}</code></span></div>
                <div class="spec-row"><span class="spec-key">Split Criterion</span><span class="spec-val"><code>{html.escape(meta['criterion'])}</code></span></div>
                <div class="spec-row"><span class="spec-key">Depth / Leaves / Nodes</span><span class="spec-val">{meta.get('depth', '—')} / {meta.get('n_leaves', '—')} / {meta.get('node_count', '—')}</span></div>
                <div class="spec-row"><span class="spec-key">Training Samples (Root)</span><span class="spec-val">{training_samples_display}</span></div>
                <div class="spec-row"><span class="spec-key">Root Gini Impurity</span><span class="spec-val">{meta.get('root_gini', 0.0):.4f}</span></div>
                <div class="spec-row"><span class="spec-key">Runtime scikit-learn</span><span class="spec-val"><code>{html.escape(meta['sklearn_runtime'])}</code></span></div>
                <div class="spec-row"><span class="spec-key">SHA-256 Prefix</span><span class="spec-val"><code>{html.escape(meta['sha256_short'])}</code></span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_right:
        feature_rows = "".join(
            f"""
            <div class="spec-row">
                <span class="spec-key">{idx}. <code>{feat}</code></span>
                <span class="spec-val" style="font-weight:500; color:#334155;">{html.escape(FEATURE_DESCRIPTIONS[feat])}</span>
            </div>
            """
            for idx, feat in enumerate(FEATURES, start=1)
        )
        st.markdown(
            f"""
            <div class="info-card">
                <h3>Exact Input Feature Contract</h3>
                {feature_rows}
            </div>
            """,
            unsafe_allow_html=True,
        )

    if meta["version_warnings"]:
        warning_text = "<br>".join(html.escape(w) for w in meta["version_warnings"])
        st.markdown(
            f"""
            <div class="notice-amber">
                <strong>Model Serialization Notice:</strong> The original <code>model.joblib</code> file
                has been preserved untouched as requested. When loaded under
                <code>scikit-learn {html.escape(meta['sklearn_runtime'])}</code>, scikit-learn reported:
                <br><br>
                <code>{warning_text}</code>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="info-card">
            <h3>Privacy & Security</h3>
            <p>
                This application processes all passenger inputs and uploaded evaluation CSV files locally
                in memory within your Streamlit session. No data is persisted to disk, sent to third-party APIs,
                or logged externally. CSV exports automatically neutralize formula-leading characters.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="info-card">
            <h3>Educational Disclaimer</h3>
            <p>
                This application is an educational machine-learning demonstration trained on historical
                Titanic passenger records. Model outputs represent statistical patterns learned from that
                specific dataset—not causal explanations, historical guarantees, or real-world advice.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(bundle: ModelBundle | None) -> str:
    """Render styled navy sidebar navigation and model status badge."""
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="sidebar-brand-title">🚢 Titanic Analytics</div>
                <div class="sidebar-brand-sub">Survival Intelligence</div>
            </div>
            <div class="sidebar-section-label">Workspace</div>
            """,
            unsafe_allow_html=True,
        )

        current = st.session_state.get(ACTIVE_PAGE_KEY, "Dashboard")
        pages = [
            "Dashboard",
            "Predict Survival",
            "Prediction History",
            "Model Analytics",
            "About & Disclaimer",
        ]
        icons = {
            "Dashboard": "🏠  Dashboard",
            "Predict Survival": "🎯  Predict Survival",
            "Prediction History": "🧾  Prediction History",
            "Model Analytics": "📊  Model Analytics",
            "About & Disclaimer": "ℹ️  About & Disclaimer",
        }
        if current not in pages:
            current = "Dashboard"

        selected = st.radio(
            "Navigation",
            options=pages,
            index=pages.index(current),
            format_func=lambda p: icons[p],
            label_visibility="collapsed",
        )
        st.session_state[ACTIVE_PAGE_KEY] = selected

        hist_count = len(get_history_dataframe(st.session_state))
        if bundle is not None:
            st.markdown(
                f"""
                <div class="sidebar-status-card">
                    <div class="sidebar-status-title">System Status</div>
                    <div class="sidebar-badge">● Model Ready</div>
                    <div>Estimator: <strong>Decision Tree</strong></div>
                    <div>sklearn: <strong>{html.escape(bundle.sklearn_version)}</strong></div>
                    <div>SHA-256: <code>{html.escape(bundle.sha256_short)}</code></div>
                    <div>Session Runs: <strong>{hist_count}</strong></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="sidebar-status-card">
                    <div class="sidebar-status-title">System Status</div>
                    <div class="sidebar-badge-error">● Model Unavailable</div>
                    <div>Check <code>model.joblib</code> in the project root.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    return selected


def render_footer() -> None:
    st.markdown(
        """
        <div class="app-footer">
            Titanic Survival Analytics • Educational Machine Learning Project •
            Powered by Streamlit, Scikit-learn, Pandas & Plotly
        </div>
        """,
        unsafe_allow_html=True,
    )
