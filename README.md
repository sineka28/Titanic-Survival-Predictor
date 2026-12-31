# Titanic Survival Prediction & Analytics

### An Interactive Machine Learning Application Built with Python and Streamlit

<p align="center">
  <a href="https://titanic-survival-predictor-d97w8xaq3hrdxkje3kmwpp.streamlit.app/">
    <img src="https://img.shields.io/badge/Live%20Demo-Launch%20App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Demo">
  </a>
  <a href="https://github.com/sineka28/Titanic-Survival-Predictor">
    <img src="https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github" alt="GitHub Repository">
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Machine%20Learning-Decision%20Tree-orange?style=flat">
  <img src="https://img.shields.io/badge/Framework-Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white">
  <img src="https://img.shields.io/badge/Status-Completed-success?style=flat">
  <img src="https://img.shields.io/badge/License-Educational-lightgrey?style=flat">
</p>

---

## 1. Overview

**Titanic Survival Prediction & Analytics** is an interactive machine learning web application designed to estimate the survival probability of Titanic passengers based on selected passenger attributes.

The project implements a Decision Tree Classification model and integrates it into a Streamlit application, allowing users to generate predictions, explore model analytics, visualize feature importance, and review prediction history.

Beyond basic prediction, the application provides an organized analytics interface that demonstrates how machine learning models can be transformed into accessible, interactive software applications.

## 2. Live Application

Experience the deployed application:

**[Launch Titanic Survival Predictor](https://titanic-survival-predictor-d97w8xaq3hrdxkje3kmwpp.streamlit.app/)**

**Source Code:** [GitHub Repository](https://github.com/sineka28/Titanic-Survival-Predictor)

**Model Development:** [Google Colab Notebook](https://colab.research.google.com/drive/1bprO2bs9pOaYdtEebujo2mToeYX17Io2?usp=sharing)

## 3. Project Objectives

- Develop a supervised machine learning classification model.
- Analyze passenger attributes associated with survival outcomes.
- Estimate passenger survival probabilities.
- Build an interactive and user-friendly web interface.
- Visualize model behaviour and feature importance.
- Deploy the trained model as an accessible web application.

## 4. Application Features

### Dashboard
- Professional analytics dashboard.
- Overview of the machine learning application.
- Key model information and navigation.

### Survival Prediction
- Interactive passenger information inputs.
- Real-time prediction using the trained model.
- Estimated survival probability.
- Clear presentation of predicted outcomes.

### Prediction History
- Session-based prediction records.
- Review previously generated predictions.
- Export prediction history as a CSV file.

### Model Analytics
- Feature importance visualization.
- Decision tree analysis.
- Model decision rules and leaf analysis.
- Optional model evaluation using uploaded labeled datasets.
- Confusion matrix and ROC analysis when supported by valid evaluation data.

### About & Disclaimer
- Project and model information.
- Technical details.
- Educational-use disclaimer.

## 5. Machine Learning Methodology

The project uses a **Decision Tree Classifier**, a supervised machine learning algorithm suitable for classification problems.

### Model Configuration

| Parameter | Value |
|---|---|
| Algorithm | Decision Tree Classifier |
| Criterion | Gini |
| Maximum Depth | 4 |
| Random State | 42 |
| Model Serialization | Joblib |
| Problem Type | Binary Classification |

### Input Features

The model uses four input features in the following exact order:

| Feature | Description |
|---|---|
| `pclass` | Passenger ticket class |
| `sex` | Encoded passenger gender |
| `age` | Passenger age |
| `fare` | Ticket fare |

**Gender Encoding:**
- Female = 1
- Male = 0

### Model Performance

The following results were obtained during the original model evaluation:

| Evaluation Metric | Result |
|---|---:|
| Baseline Accuracy | 59.4% |
| Training Accuracy | 84.8% |
| Testing Accuracy | 79.7% |

The testing accuracy indicates that the trained model achieved approximately 79.7% accuracy on the original held-out test dataset.

### Feature Importance

The model identified the following relative feature importance values:

| Feature | Importance |
|---|---:|
| Gender | 54.51% |
| Passenger Class | 23.50% |
| Age | 13.76% |
| Fare | 8.24% |

Gender and passenger class were the most influential features in the trained decision tree.

## 6. Technology Stack

| Technology | Application |
|---|---|
| Python | Core programming language |
| Pandas | Data manipulation |
| NumPy | Numerical computation |
| Scikit-learn | Machine learning |
| Joblib | Model serialization |
| Streamlit | Web application development |
| Plotly | Interactive visualizations |
| Pytest | Automated testing |
| Git | Version control |
| GitHub | Source code management |
| Streamlit Community Cloud | Deployment |

## 7. Project Architecture

The application follows a modular architecture that separates model operations, application configuration, visualizations, prediction history, and user interface components.

```text
User
  |
  v
Streamlit Web Application
  |
  v
Application Interface
  |
  +----------------------+
  |                      |
  v                      v
Prediction Interface   Analytics Dashboard
  |                      |
  v                      v
Model Service         Visualization Modules
  |
  v
Trained Decision Tree Model
  |
  v
Survival Prediction
  |
  v
Probability & Results
```

## 8. Repository Structure

```text
Titanic-Survival-Predictor/
│
├── app.py
├── model.joblib
├── requirements.txt
├── README.md
│
├── .streamlit/
│   └── config.toml
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── model_service.py
│   ├── history.py
│   ├── styles.py
│   ├── charts.py
│   └── views.py
│
└── tests/
    └── test_app_core.py
```

## 9. Installation and Local Setup

Follow these steps to run the application locally.

### Prerequisites

- Python 3.10 or compatible version.
- Git installed on your system.
- Internet connection for dependency installation.

### Step 1: Clone the repository

```bash
git clone https://github.com/sineka28/Titanic-Survival-Predictor.git
```

### Step 2: Navigate to the project directory

```bash
cd Titanic-Survival-Predictor
```

### Step 3: Create a virtual environment

```bash
python -m venv venv
```

### Step 4: Activate the environment

**Windows:**

```bash
venv\Scripts\activate
```

### Step 5: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Launch the application

```bash
streamlit run app.py
```

The application will be accessible at:

```text
http://localhost:8501
```

## 10. Testing

Automated tests are included to validate important application components and model-related functionality.

Run the test suite:

```bash
python -m pytest tests/test_app_core.py -v
```

**Latest recorded result: 23 tests passed.**

## 11. Deployment

The application is deployed through **Streamlit Community Cloud**.

Deployment workflow:

1. Maintain the source code in GitHub.
2. Connect the GitHub repository to Streamlit Community Cloud.
3. Select the `main` branch.
4. Set `app.py` as the application entry point.
5. Install dependencies using `requirements.txt`.
6. Access the deployed application through its public URL.

**[Open Live Application](https://titanic-survival-predictor-d97w8xaq3hrdxkje3kmwpp.streamlit.app/)**

## 12. Future Improvements

Potential enhancements include:

- Comparing multiple classification algorithms.
- Adding cross-validation and additional evaluation metrics.
- Improving model explainability.
- Expanding interactive data visualizations.
- Adding further analytical insights.

## 13. Limitations and Disclaimer

This application is developed for educational and demonstration purposes using historical Titanic passenger data.

- Predictions are generated from a trained machine learning model.
- Results represent model estimates, not guaranteed historical outcomes.
- Model performance depends on the training data and selected features.
- The application is not intended for real-world decision-making.

## 14. Project Resources

| Resource | Access |
|---|---|
| GitHub Repository | [View Source Code](https://github.com/sineka28/Titanic-Survival-Predictor) |
| Live Application | [Open Web App](https://titanic-survival-predictor-d97w8xaq3hrdxkje3kmwpp.streamlit.app/) |
| Google Colab | [View Development Notebook](https://colab.research.google.com/drive/1bprO2bs9pOaYdtEebujo2mToeYX17Io2?usp=sharing) |

## 15. Author

**Sineka K**

B.Tech – Artificial Intelligence and Data Science

Areas of Interest:
- Artificial Intelligence
- Machine Learning
- Data Science
- Python Development

---

<p align="center">
  <strong>Designed and Developed with Python, Machine Learning & Streamlit.</strong>
  <br><br>
  ⭐ If you find this project interesting, consider starring the repository!
</p>
