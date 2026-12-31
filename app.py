
import streamlit as st
import pandas as pd
import joblib

FEATURES = ["pclass", "sex", "age", "fare"]


# Load model once
@st.cache_resource
def load_model():
    return joblib.load("model.joblib")


# Page configuration
st.set_page_config(
    page_title="Titanic Survival Predictor",
    page_icon="🚢",
    layout="centered"
)


# Application title
st.title("🚢 Titanic Survival Predictor")

st.write(
    "Enter passenger details to estimate "
    "the probability of survival."
)


# Passenger inputs
pclass = st.selectbox(
    "Ticket Class",
    [1, 2, 3]
)

sex = st.radio(
    "Gender",
    ["Female", "Male"]
)

age = st.slider(
    "Passenger Age",
    1, 80, 30
)

fare = st.slider(
    "Ticket Fare",
    0, 500, 30
)


# Prediction
if st.button("Predict Survival"):

    try:
        model = load_model()

        data = pd.DataFrame(
            [[pclass, 1 if sex == "Female" else 0, age, fare]],
            columns=FEATURES
        )

        probability = model.predict_proba(data)[0][1]
        prediction = model.predict(data)[0]

        st.metric(
            "Estimated Survival Probability",
            f"{probability:.1%}"
        )

        if prediction == 1:
            st.success("The model predicts: Survived")
        else:
            st.warning("The model predicts: Not Survived")

    except FileNotFoundError:
        st.error(
            "Model file is missing. Please add model.joblib."
        )

    except Exception as e:
        st.error(f"Prediction error: {e}")


# Disclaimer
st.caption(
    "Educational project using a historical Titanic dataset. "
    "Predictions are not real-world advice."
)
