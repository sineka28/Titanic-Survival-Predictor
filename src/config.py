"""Application constants, design palette, and model schema configuration."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "model.joblib"

# Preserve the exact feature order expected by model.joblib.
FEATURES: list[str] = ["pclass", "sex", "age", "fare"]

FEATURE_LABELS: dict[str, str] = {
    "pclass": "Ticket Class (pclass)",
    "sex": "Sex (sex)",
    "age": "Age in Years (age)",
    "fare": "Ticket Fare in £ (fare)",
}

FEATURE_DESCRIPTIONS: dict[str, str] = {
    "pclass": "Passenger ticket class: 1 = First, 2 = Second, 3 = Third.",
    "sex": "Encoded gender expected by the model: 1 = Female, 0 = Male.",
    "age": "Passenger age in years (validated between 0.5 and 100).",
    "fare": "Ticket fare paid in historical GBP (validated between 0 and 600).",
}

CLASS_LABELS: dict[int, str] = {
    0: "Not Survived",
    1: "Survived",
}

PCLASS_OPTIONS: list[int] = [1, 2, 3]
PCLASS_LABELS: dict[int, str] = {
    1: "1st Class — Upper Deck",
    2: "2nd Class — Middle Deck",
    3: "3rd Class — Lower Deck",
}

SEX_OPTIONS: list[str] = ["Female", "Male"]
SEX_ENCODING: dict[str, int] = {"Female": 1, "Male": 0}

AGE_MIN: float = 0.5
AGE_MAX: float = 100.0
AGE_DEFAULT: int = 30

FARE_MIN: float = 0.0
FARE_MAX: float = 600.0
FARE_DEFAULT: float = 30.0

MAX_UPLOAD_MB: int = 10
SESSION_HISTORY_KEY: str = "titanic_prediction_history"
ACTIVE_PAGE_KEY: str = "titanic_active_page"

NAV_PAGES: list[str] = [
    "Dashboard",
    "Predict Survival",
    "Prediction History",
    "Model Analytics",
    "About & Disclaimer",
]

# Enterprise navy-blue and white palette.
COLORS: dict[str, str] = {
    "navy_950": "#0F172A",       # Primary navy
    "navy_900": "#0F172A",       # Primary navy
    "navy_800": "#172554",       # Elevated navy surface
    "navy_700": "#1E3A8A",       # Secondary navy
    "blue_600": "#2563EB",       # Accent blue
    "blue_500": "#3B82F6",       # Interactive highlight blue
    "blue_100": "#DBEAFE",       # Soft blue border/tint
    "blue_50": "#EFF6FF",        # Light blue surface
    "text_primary": "#0F172A",   # High-contrast primary text
    "text_secondary": "#475569", # Accessible secondary text
    "text_muted": "#64748B",     # Subtle metadata text (never faint)
    "slate_900": "#0F172A",
    "slate_700": "#334155",
    "slate_600": "#475569",
    "slate_500": "#64748B",
    "slate_300": "#CBD5E1",
    "border": "#E2E8F0",
    "slate_200": "#E2E8F0",
    "slate_100": "#F1F5F9",
    "bg_main": "#F8FAFC",
    "slate_50": "#F8FAFC",
    "white": "#FFFFFF",
    "survived": "#15803D",       # Success
    "survived_light": "#DCFCE7",
    "not_survived": "#DC2626",   # Error
    "not_survived_light": "#FEE2E2",
    "amber": "#D97706",          # Warning
    "amber_dark": "#92400E",     # High-contrast warning text on light amber bg
    "amber_light": "#FEF3C7",
}

APP_TITLE = "Titanic Survival Analytics"
APP_SUBTITLE = "Enterprise-Grade Historical Survival Prediction Platform"
