from __future__ import annotations

from datetime import datetime

import streamlit as st

from analysis.sales import yearly_sales_to_dataframe
from api.client import ApiClientError, InvalidApiResponseError, InvalidJsonError
from components.states import render_backend_error, render_empty_state
from config.settings import Settings
from utils.cache import car_sales_api_from_settings, clear_backend_cache, load_yearly_sales_response
from utils.validation import DataValidationError

VERIFIED_ENDPOINT = "GET /api/car-sales/yearly-count"


def render(settings: Settings) -> None:
    st.subheader("Settings & Diagnostics")
    st.caption("Backend connectivity and application runtime checks.")

    st.markdown("### Connection")
    url_col, timeout_col = st.columns([2, 1])
    with url_col:
        st.text_input("Spring Boot base URL", value=settings.spring_boot_base_url, disabled=True)
    with timeout_col:
        st.text_input("API timeout seconds", value=str(settings.api_timeout_seconds), disabled=True)
        st.text_input("AI timeout seconds", value=str(settings.ai_timeout_seconds), disabled=True)

    st.markdown("### Diagnostics")
    if st.button("Run diagnostics", width="content"):
        clear_backend_cache()
        _render_diagnostics(settings)
    else:
        st.caption("Run diagnostics to check backend health and verified API connectivity.")

    st.markdown("### Configuration")
    st.text_input("Analytics architecture", value="Spring Boot REST API -> Python -> Pandas -> Plotly -> Streamlit", disabled=True)
    st.markdown("### Application")
    st.caption("Python does not connect directly to MySQL, execute SQL, or call Ollama directly.")


def _render_diagnostics(settings: Settings) -> None:
    try:
        message = car_sales_api_from_settings(settings).check_health()
    except ApiClientError as error:
        st.metric("Backend status", "Disconnected")
        render_backend_error(error)
        return

    st.metric("Backend status", "Connected")
    st.success(message.strip())
    st.caption(f"Last successful health check: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    _render_verified_api_check(settings)


def _render_verified_api_check(settings: Settings) -> None:
    st.text_input("Verified endpoint", value=VERIFIED_ENDPOINT, disabled=True)
    try:
        api_response = load_yearly_sales_response(settings.spring_boot_base_url, settings.api_timeout_seconds)
        frame = yearly_sales_to_dataframe(api_response.data)
    except (ApiClientError, InvalidApiResponseError, InvalidJsonError, DataValidationError, ValueError) as error:
        render_backend_error(error)
        return

    st.metric("Verified API rows", len(frame))
    st.caption(
        f"ApiResponse: success={api_response.success}, statusCode={api_response.status_code}, "
        f"message='{api_response.message}'"
    )
    if frame.empty:
        render_empty_state(
            "Verified endpoint returned no rows.",
            "The backend call succeeded, but yearly-count data is empty.",
        )
        return
    st.dataframe(frame.head(20), width="stretch", hide_index=True)
