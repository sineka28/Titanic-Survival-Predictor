"""Entry point for the Titanic Survival Analytics Streamlit application."""

from __future__ import annotations

import streamlit as st

from src.config import APP_TITLE
from src.model_service import ModelBundle, ModelLoadError, load_model_bundle
from src.styles import inject_theme
from src.views import (
    render_about_view,
    render_analytics_view,
    render_dashboard_view,
    render_footer,
    render_history_view,
    render_predict_view,
    render_sidebar,
)


@st.cache_resource(show_spinner=False)
def get_cached_model_bundle() -> ModelBundle:
    """Cache the loaded model artifact across reruns and user sessions."""
    return load_model_bundle()


def main() -> None:
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="🚢",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    inject_theme()

    bundle: ModelBundle | None = None
    load_error: str | None = None
    try:
        bundle = get_cached_model_bundle()
    except ModelLoadError as exc:
        load_error = str(exc)

    selected_page = render_sidebar(bundle)

    if load_error is not None or bundle is None:
        st.error(f"Unable to start predictor: {load_error or 'Unknown model loading error.'}")
        st.stop()

    if selected_page == "Dashboard":
        render_dashboard_view(bundle)
    elif selected_page == "Predict Survival":
        render_predict_view(bundle)
    elif selected_page == "Prediction History":
        render_history_view()
    elif selected_page == "Model Analytics":
        render_analytics_view(bundle)
    elif selected_page == "About & Disclaimer":
        render_about_view(bundle)

    render_footer()


if __name__ == "__main__":
    main()
