# Titanic-Survival-Predictor

Development of an interactive machine learning application for predicting Titanic passenger survival probabilities using a Decision Tree Classification model. Built with Python, Scikit-learn, Pandas, and Streamlit, featuring dynamic user inputs and real-time predictive insights.

Now upgraded into a modular, enterprise-style **navy-blue and white AI analytics web application** powered by Streamlit and Plotly, with high-contrast light-theme enforcement, verified model analytics, session prediction history, and automated tests.

---

## Features

1. **Dashboard Overview** — Executive hero banner, verified KPI cards extracted directly from `model.joblib` (571 training samples, 4 features, depth 4, 16 leaves, 31 nodes), training root class distribution donut chart, Gini feature importance chart, and quick-action navigation cards.
2. **Predict Survival** — Strictly validated passenger input form (`pclass`, `sex`, `age`, `fare`), optional passenger label, survival verdict card, interactive **Plotly survival probability gauge**, passenger input summary grid, and exact **decision-tree path explanation**.
3. **Prediction History** — Session-scoped prediction log with summary KPIs, prediction filtering, progress bar probabilities, clear-history control, and **spreadsheet-safe CSV export** (neutralizes formula-leading characters).
4. **Model Analytics** — Three verified tabs:
   - *Feature Importance*: Verified Gini importances bar chart and breakdown table.
   - *Decision Tree Structure*: Survival probability chart and searchable summary table across all 16 leaves, plus raw `export_text` decision rules.
   - *Performance & Confusion Matrix*: Interactive **labeled CSV uploader** (max 10 MB) to compute live, verified Accuracy, Precision, Recall, F1, ROC-AUC, **Confusion Matrix heatmap**, and **ROC curve** without fabricated static metrics.
5. **About & Disclaimer** — Preserved estimator metadata, exact feature contract, `model.joblib` SHA-256 fingerprint, transparent scikit-learn serialization notice, privacy statement, and educational disclaimer.

---

## Preserved Model Contract

The original trained `model.joblib` file is preserved completely unchanged:

- **Estimator**: `DecisionTreeClassifier(max_depth=4, random_state=42, criterion='gini')`
- **Exact Feature Order**: `["pclass", "sex", "age", "fare"]`
- **Gender Encoding**: `Female = 1`, `Male = 0`
- **Target Classes**: `0 = Not Survived`, `1 = Survived`
- **Compatibility**: Pinned to `scikit-learn==1.9.1`

---

## Project Structure

```text
Titanic-Survival-Predictor/
├── .streamlit/
│   └── config.toml            # Locked light-theme configuration for high contrast
├── src/
│   ├── __init__.py
│   ├── config.py              # Constants, feature contract, validation bounds & palette
│   ├── model_service.py       # Cached loader, validation, predictions, tree analytics & CSV evaluator
│   ├── history.py             # Session-state history helpers & safe CSV export
│   ├── styles.py              # Responsive navy-blue & white enterprise CSS theme
│   ├── charts.py              # High-contrast Plotly charts & adaptive confusion matrix
│   └── views.py               # Modular UI views for all five application pages
├── tests/
│   └── test_app_core.py       # Automated pytest & Streamlit AppTest verification suite
├── app.py                     # Main Streamlit entry point & sidebar navigation
├── model.joblib               # Preserved trained Decision Tree model
├── requirements.txt           # Runtime dependencies
└── README.md
```

---

## Installation

```bash
pip install -r requirements.txt
```

Runtime dependencies (`requirements.txt`):
- `streamlit>=1.38.0`
- `scikit-learn==1.9.1`
- `pandas>=2.2.0`
- `joblib>=1.4.0`
- `plotly>=5.22.0`

---

## Running the Application

```bash
python -m streamlit run app.py
```

---

## Running Automated Tests

Install `pytest` if not already available, then run:

```bash
python -m pytest tests/test_app_core.py -v
```

---

## Privacy & Educational Disclaimer

All passenger inputs and uploaded evaluation CSV files are processed strictly in memory within the active Streamlit session and are never transmitted externally or persisted to disk. This project is for educational demonstration using historical Titanic records and is not intended as real-world advice.
