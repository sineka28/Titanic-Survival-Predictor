"""High-contrast Plotly visualizations for the enterprise navy-and-white dashboard."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from src.config import COLORS

_FONT_FAMILY = "Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
_AXIS_TITLE_FONT = {"size": 13, "color": COLORS["text_primary"], "family": _FONT_FAMILY}
_AXIS_TICK_FONT = {"size": 12, "color": COLORS["slate_700"], "family": _FONT_FAMILY}
_HOVER_LABEL = {
    "bgcolor": COLORS["navy_900"],
    "bordercolor": COLORS["navy_900"],
    "font": {"color": "#FFFFFF", "family": _FONT_FAMILY, "size": 12},
}


def _base_layout(title: str, height: int = 340) -> dict:
    """Shared high-contrast light layout immune to OS/browser dark-mode bleed."""
    return {
        "template": "plotly_white",
        "title": {
            "text": f"<b>{title}</b>",
            "font": {"size": 15, "color": COLORS["text_primary"], "family": _FONT_FAMILY},
            "x": 0.01,
            "xanchor": "left",
        },
        "height": height,
        "margin": {"l": 28, "r": 28, "t": 58, "b": 34},
        "paper_bgcolor": COLORS["white"],
        "plot_bgcolor": COLORS["white"],
        "font": {"family": _FONT_FAMILY, "color": COLORS["text_primary"], "size": 12},
        "hoverlabel": _HOVER_LABEL,
    }


def create_survival_gauge(survival_prob: float) -> go.Figure:
    """Create a crisp, high-contrast survival probability gauge (0% to 100%)."""
    pct = max(0.0, min(100.0, survival_prob * 100.0))
    bar_color = COLORS["survived"] if pct >= 50.0 else COLORS["not_survived"]

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=pct,
            number={
                "suffix": "%",
                "valueformat": ".1f",
                "font": {"size": 44, "color": COLORS["text_primary"], "family": _FONT_FAMILY},
            },
            title={
                "text": "<b>Estimated Survival Probability</b>",
                "font": {"size": 14, "color": COLORS["slate_700"], "family": _FONT_FAMILY},
            },
            gauge={
                "axis": {
                    "range": [0, 100],
                    "dtick": 20,
                    "tickwidth": 1.5,
                    "tickcolor": COLORS["slate_600"],
                    "tickfont": {"size": 12, "color": COLORS["slate_700"], "family": _FONT_FAMILY},
                },
                "bar": {"color": bar_color, "thickness": 0.34},
                "bgcolor": COLORS["slate_100"],
                "borderwidth": 1.5,
                "bordercolor": COLORS["border"],
                "steps": [
                    {"range": [0, 35], "color": "#FEE2E2"},
                    {"range": [35, 50], "color": "#FEF3C7"},
                    {"range": [50, 75], "color": "#DBEAFE"},
                    {"range": [75, 100], "color": "#DCFCE7"},
                ],
                "threshold": {
                    "line": {"color": COLORS["navy_900"], "width": 3.5},
                    "thickness": 0.88,
                    "value": 50,
                },
            },
        )
    )
    fig.update_layout(
        template="plotly_white",
        height=300,
        margin={"l": 30, "r": 30, "t": 48, "b": 14},
        paper_bgcolor=COLORS["white"],
        plot_bgcolor=COLORS["white"],
        font={"family": _FONT_FAMILY, "color": COLORS["text_primary"]},
    )
    return fig


def create_class_distribution_chart(not_survived: int, survived: int) -> go.Figure:
    """Donut chart showing the verified class balance encoded in model.joblib."""
    fig = go.Figure(
        data=[
            go.Pie(
                labels=["Not Survived", "Survived"],
                values=[not_survived, survived],
                hole=0.62,
                sort=False,
                marker={
                    "colors": [COLORS["navy_900"], COLORS["blue_600"]],
                    "line": {"color": COLORS["white"], "width": 3},
                },
                textinfo="percent",
                textposition="inside",
                insidetextfont={"size": 13, "color": "#FFFFFF", "family": _FONT_FAMILY},
                hovertemplate="<b>%{label}</b><br>Samples: %{value:,}<br>Share: %{percent}<extra></extra>",
            )
        ]
    )
    total = not_survived + survived
    layout = _base_layout("Training Split Class Distribution (Tree Root)", height=340)
    layout["annotations"] = [
        {
            "text": (
                f"<b style='color:#0F172A;font-size:22px'>{total:,}</b>"
                "<br><span style='font-size:12px;color:#475569'>Samples</span>"
            ),
            "x": 0.5,
            "y": 0.5,
            "font": {"size": 20, "color": COLORS["text_primary"], "family": _FONT_FAMILY},
            "showarrow": False,
        }
    ]
    layout["showlegend"] = True
    layout["legend"] = {
        "orientation": "h",
        "yanchor": "top",
        "y": -0.04,
        "x": 0.5,
        "xanchor": "center",
        "font": {"size": 12, "color": COLORS["text_primary"], "family": _FONT_FAMILY},
    }
    layout["margin"] = {"l": 20, "r": 20, "t": 58, "b": 46}
    fig.update_layout(**layout)
    return fig


def create_feature_importance_chart(importance_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart displaying verified Gini feature importances."""
    ordered = importance_df.sort_values("importance_pct", ascending=True)
    bar_colors = [
        COLORS["navy_700"] if idx == len(ordered) - 1 else COLORS["blue_600"]
        for idx in range(len(ordered))
    ]

    fig = go.Figure(
        go.Bar(
            x=ordered["importance_pct"],
            y=ordered["label"],
            orientation="h",
            marker={"color": bar_colors, "cornerradius": 6},
            text=[f"<b>{val:.2f}%</b>" for val in ordered["importance_pct"]],
            textposition="outside",
            textfont={"size": 12, "color": COLORS["text_primary"], "family": _FONT_FAMILY},
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>Gini Importance: %{x:.2f}%<extra></extra>",
        )
    )
    layout = _base_layout("Verified Gini Feature Importances", height=340)
    layout["xaxis"] = {
        "title": {"text": "Importance (%)", "font": _AXIS_TITLE_FONT},
        "tickfont": _AXIS_TICK_FONT,
        "range": [0, max(70.0, float(ordered["importance_pct"].max()) * 1.24)],
        "gridcolor": COLORS["border"],
        "linecolor": COLORS["slate_300"],
        "showline": True,
        "zeroline": False,
    }
    layout["yaxis"] = {
        "title": "",
        "tickfont": {"size": 12, "color": COLORS["text_primary"], "family": _FONT_FAMILY},
        "automargin": True,
        "showgrid": False,
    }
    layout["margin"] = {"l": 16, "r": 60, "t": 58, "b": 48}
    fig.update_layout(**layout)
    return fig


def create_leaf_probability_chart(leaf_df: pd.DataFrame) -> go.Figure:
    """Bar chart comparing survival probability across every decision leaf."""
    ordered = leaf_df.sort_values("survival_pct", ascending=True).copy()
    ordered["leaf_label"] = ordered["leaf_id"].apply(lambda x: f"Leaf #{x}")
    colors = [
        COLORS["survived"] if pred == "Survived" else COLORS["not_survived"]
        for pred in ordered["predicted_class"]
    ]

    fig = go.Figure(
        go.Bar(
            x=ordered["survival_pct"],
            y=ordered["leaf_label"],
            orientation="h",
            marker={"color": colors, "opacity": 0.92, "cornerradius": 4},
            text=[
                f"{pct:.1f}%  (n={n})"
                for pct, n in zip(ordered["survival_pct"], ordered["samples"])
            ],
            textposition="outside",
            textfont={"size": 11, "color": COLORS["text_primary"], "family": _FONT_FAMILY},
            cliponaxis=False,
            customdata=ordered[["rule_summary", "gini_impurity", "predicted_class"]],
            hovertemplate=(
                "<b>%{y}</b> — %{customdata[2]}<br>"
                "Survival Probability: %{x:.1f}%<br>"
                "Gini Impurity: %{customdata[1]}<br>"
                "Rule: %{customdata[0]}<extra></extra>"
            ),
            showlegend=False,
        )
    )
    # Legend swatches for immediate semantic clarity
    fig.add_trace(
        go.Bar(
            x=[None],
            y=[None],
            orientation="h",
            name="Predicted Survived",
            marker={"color": COLORS["survived"]},
        )
    )
    fig.add_trace(
        go.Bar(
            x=[None],
            y=[None],
            orientation="h",
            name="Predicted Not Survived",
            marker={"color": COLORS["not_survived"]},
        )
    )

    layout = _base_layout("Survival Probability by Decision Tree Leaf (All 16 Leaves)", height=540)
    layout["barmode"] = "overlay"
    layout["xaxis"] = {
        "title": {"text": "Survival Probability (%)", "font": _AXIS_TITLE_FONT},
        "tickfont": _AXIS_TICK_FONT,
        "range": [0, 122],
        "gridcolor": COLORS["border"],
        "linecolor": COLORS["slate_300"],
        "showline": True,
    }
    layout["yaxis"] = {
        "title": "",
        "tickfont": {"size": 12, "color": COLORS["text_primary"], "family": _FONT_FAMILY},
        "automargin": True,
        "showgrid": False,
    }
    layout["legend"] = {
        "orientation": "h",
        "yanchor": "bottom",
        "y": 1.01,
        "x": 1.0,
        "xanchor": "right",
        "font": {"size": 12, "color": COLORS["text_primary"], "family": _FONT_FAMILY},
    }
    layout["margin"] = {"l": 18, "r": 76, "t": 76, "b": 48}
    fig.update_layout(**layout)
    return fig


def create_confusion_matrix_chart(cm: np.ndarray) -> go.Figure:
    """Annotated heatmap with adaptive light/dark cell text contrast."""
    total = int(cm.sum()) if cm.size else 0
    z_min = float(cm.min()) if cm.size else 0.0
    z_max = float(cm.max()) if cm.size else 1.0
    z_mid = z_min + (z_max - z_min) * 0.52
    labels = ["Not Survived (0)", "Survived (1)"]

    fig = go.Figure(
        data=go.Heatmap(
            z=cm,
            x=labels,
            y=labels,
            colorscale=[[0.0, "#EFF6FF"], [0.45, "#60A5FA"], [1.0, "#0F172A"]],
            showscale=True,
            colorbar={
                "tickfont": {"size": 11, "color": COLORS["slate_700"], "family": _FONT_FAMILY},
                "outlinecolor": COLORS["border"],
                "outlinewidth": 1,
            },
            hovertemplate="Actual: %{y}<br>Predicted: %{x}<br>Count: %{z}<extra></extra>",
        )
    )

    annotations = []
    for r_idx in range(cm.shape[0]):
        for c_idx in range(cm.shape[1]):
            val = int(cm[r_idx, c_idx])
            pct = (val / total * 100.0) if total > 0 else 0.0
            font_color = "#FFFFFF" if val >= z_mid else COLORS["text_primary"]
            annotations.append(
                {
                    "x": labels[c_idx],
                    "y": labels[r_idx],
                    "text": f"<b>{val}</b><br>({pct:.1f}%)",
                    "showarrow": False,
                    "font": {"size": 16, "color": font_color, "family": _FONT_FAMILY},
                }
            )

    layout = _base_layout("Confusion Matrix (Verified Evaluation Data)", height=370)
    layout["annotations"] = annotations
    layout["xaxis"] = {
        "title": {"text": "Predicted Label", "font": _AXIS_TITLE_FONT},
        "tickfont": _AXIS_TICK_FONT,
        "side": "bottom",
        "showgrid": False,
    }
    layout["yaxis"] = {
        "title": {"text": "Actual Label", "font": _AXIS_TITLE_FONT},
        "tickfont": _AXIS_TICK_FONT,
        "autorange": "reversed",
        "showgrid": False,
    }
    layout["margin"] = {"l": 28, "r": 24, "t": 58, "b": 58}
    fig.update_layout(**layout)
    return fig


def create_roc_curve_chart(fpr: np.ndarray, tpr: np.ndarray, auc_value: float) -> go.Figure:
    """ROC curve plot for verified binary evaluation results."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=fpr,
            y=tpr,
            mode="lines",
            name=f"Decision Tree (AUC = {auc_value:.3f})",
            line={"color": COLORS["navy_700"], "width": 3},
            fill="tozeroy",
            fillcolor="rgba(37, 99, 235, 0.14)",
            hovertemplate="FPR: %{x:.3f}<br>TPR: %{y:.3f}<extra>Decision Tree</extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            name="Random Baseline (AUC = 0.500)",
            line={"color": COLORS["slate_600"], "width": 1.8, "dash": "dash"},
            hovertemplate="FPR: %{x:.2f}<br>TPR: %{y:.2f}<extra>Baseline</extra>",
        )
    )
    layout = _base_layout("ROC Curve (Verified Evaluation Data)", height=370)
    layout["xaxis"] = {
        "title": {"text": "False Positive Rate", "font": _AXIS_TITLE_FONT},
        "tickfont": _AXIS_TICK_FONT,
        "range": [-0.01, 1.01],
        "gridcolor": COLORS["border"],
        "linecolor": COLORS["slate_300"],
        "showline": True,
    }
    layout["yaxis"] = {
        "title": {"text": "True Positive Rate", "font": _AXIS_TITLE_FONT},
        "tickfont": _AXIS_TICK_FONT,
        "range": [-0.01, 1.03],
        "gridcolor": COLORS["border"],
        "linecolor": COLORS["slate_300"],
        "showline": True,
    }
    layout["legend"] = {
        "orientation": "h",
        "yanchor": "top",
        "y": -0.22,
        "x": 0.5,
        "xanchor": "center",
        "font": {"size": 12, "color": COLORS["text_primary"], "family": _FONT_FAMILY},
    }
    layout["margin"] = {"l": 44, "r": 24, "t": 58, "b": 82}
    fig.update_layout(**layout)
    return fig
