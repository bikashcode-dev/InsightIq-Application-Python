from __future__ import annotations

import logging

import streamlit as st

from api.client import ApiClientError, ApiHttpError, BackendUnavailableError, InvalidApiResponseError, InvalidJsonError
from utils.validation import DataValidationError

logger = logging.getLogger(__name__)


def render_backend_error(error: Exception) -> None:
    logger.warning("User-facing backend error type: %s", type(error).__name__)
    if isinstance(error, BackendUnavailableError):
        st.error("InsightIQ backend is currently unavailable.")
        st.caption("Please start the Spring Boot service and try again.")
    elif isinstance(error, ApiHttpError):
        st.error("We couldn't retrieve this analysis right now.")
        st.caption(f"Backend returned HTTP {error.status_code}.")
    elif isinstance(error, InvalidJsonError):
        st.error("Backend returned invalid JSON.")
        st.caption("The API response could not be parsed safely.")
    elif isinstance(error, (InvalidApiResponseError, DataValidationError, ValueError)):
        st.error("Backend response structure was not valid for this view.")
        st.caption("The application protected the UI from rendering unreliable data.")
    else:
        st.error("Unexpected application error while loading backend data.")
        st.caption("Check developer logs for details.")


def render_empty_state(title: str, body: str) -> None:
    st.info(title)
    st.caption(body)


def render_planned_state(title: str, body: str) -> None:
    st.warning(title)
    st.caption(body)


def handle_api_error(error: ApiClientError) -> None:
    render_backend_error(error)
