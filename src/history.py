"""Session-scoped prediction history helpers and safe CSV export."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, MutableMapping

import pandas as pd

from src.config import SESSION_HISTORY_KEY
from src.model_service import PredictionResult

HISTORY_COLUMNS: list[str] = [
    "timestamp_utc",
    "passenger_label",
    "pclass",
    "sex",
    "age",
    "fare",
    "prediction",
    "survival_probability",
    "non_survival_probability",
    "leaf_id",
]

_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _sanitize_csv_cell(value: Any) -> Any:
    """Prevent spreadsheet formula injection when exporting user-supplied text."""
    if isinstance(value, str) and value.startswith(_FORMULA_PREFIXES):
        return "'" + value
    return value


def ensure_history(session_state: MutableMapping[str, Any]) -> list[dict[str, Any]]:
    """Initialize and return the current session's prediction history list."""
    if SESSION_HISTORY_KEY not in session_state:
        session_state[SESSION_HISTORY_KEY] = []
    return session_state[SESSION_HISTORY_KEY]


def append_prediction(
    session_state: MutableMapping[str, Any],
    result: PredictionResult,
    passenger_label: str = "",
) -> dict[str, Any]:
    """Append a verified prediction record to session history."""
    history = ensure_history(session_state)
    clean_label = " ".join(passenger_label.strip().split())[:60]
    if not clean_label:
        clean_label = f"Passenger #{len(history) + 1}"

    record: dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        "passenger_label": clean_label,
        "pclass": result.pclass,
        "sex": result.sex_label,
        "age": result.age,
        "fare": result.fare,
        "prediction": result.prediction_label,
        "survival_probability": round(result.survival_probability * 100.0, 2),
        "non_survival_probability": round(result.non_survival_probability * 100.0, 2),
        "leaf_id": result.leaf_id,
    }
    history.insert(0, record)
    return record


def clear_history(session_state: MutableMapping[str, Any]) -> None:
    """Remove all prediction records from the current session."""
    session_state[SESSION_HISTORY_KEY] = []


def get_history_dataframe(session_state: MutableMapping[str, Any]) -> pd.DataFrame:
    """Return session prediction history as a cleanly typed DataFrame."""
    history = ensure_history(session_state)
    if not history:
        return pd.DataFrame(columns=HISTORY_COLUMNS)
    return pd.DataFrame(history, columns=HISTORY_COLUMNS)


def summarize_history(df: pd.DataFrame) -> dict[str, Any]:
    """Compute aggregate KPIs from the current session prediction history."""
    if df.empty:
        return {
            "total": 0,
            "survived_count": 0,
            "not_survived_count": 0,
            "avg_survival_pct": 0.0,
        }
    survived_count = int((df["prediction"] == "Survived").sum())
    not_survived_count = int((df["prediction"] == "Not Survived").sum())
    return {
        "total": int(len(df)),
        "survived_count": survived_count,
        "not_survived_count": not_survived_count,
        "avg_survival_pct": float(df["survival_probability"].mean()),
    }


def export_history_csv(df: pd.DataFrame) -> bytes:
    """Serialize prediction history to UTF-8 CSV bytes with formula protection."""
    safe_df = df.copy()
    for col in safe_df.columns:
        if safe_df[col].dtype == object or pd.api.types.is_string_dtype(safe_df[col]):
            safe_df[col] = safe_df[col].map(_sanitize_csv_cell)

    renamed = safe_df.rename(
        columns={
            "timestamp_utc": "Timestamp (UTC)",
            "passenger_label": "Passenger",
            "pclass": "Ticket Class",
            "sex": "Sex",
            "age": "Age (Years)",
            "fare": "Fare (£)",
            "prediction": "Prediction",
            "survival_probability": "Survival Probability (%)",
            "non_survival_probability": "Non-Survival Probability (%)",
            "leaf_id": "Decision Leaf ID",
        }
    )
    return renamed.to_csv(index=False).encode("utf-8")
