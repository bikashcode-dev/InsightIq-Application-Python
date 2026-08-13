from __future__ import annotations

import streamlit as st

from api.client import ApiClientError
from components.chat import (
    render_ai_foundation_note,
    render_ai_result,
    render_ai_workspace_result,
    render_chat_history,
    render_suggested_questions,
)
from components.states import render_backend_error
from config.settings import Settings
from utils.cache import get_analyst_service

SUGGESTED_QUESTIONS = [
    "How many cars were sold in 2023?",
    "Compare 2023 and 2024",
    "Which brand sold the most cars?",
    "Which state had the highest sales?",
    "Show monthly sales for 2024",
]


def render(settings: Settings) -> None:
    st.subheader("AI Analyst")
    render_ai_foundation_note()
    st.caption("Ask -> Answer -> Insight -> Explore next -> Follow-up")

    left, right = st.columns([1, 1])
    with left:
        st.caption("Ask InsightIQ questions about your sales data in natural language.")
    with right:
        if st.button("Clear conversation", width="stretch"):
            _reset_ai_state()
            st.rerun()

    _ensure_ai_state()

    question = _render_question_form()
    if question:
        _handle_question(settings, question)

    workspace_col, history_col = st.columns([1.2, 1])
    with workspace_col:
        render_ai_workspace_result(st.session_state.ai_latest_result)
        active_suggestions = st.session_state.ai_followups or SUGGESTED_QUESTIONS
        selected_suggestion = render_suggested_questions(active_suggestions, key_prefix="ai-followup")
        if selected_suggestion:
            _handle_question(settings, selected_suggestion)
    with history_col:
        st.markdown("### Current Session")
        render_chat_history(st.session_state.ai_messages)


def _render_question_form() -> str | None:
    with st.form("ai-question-form", clear_on_submit=True):
        question = st.text_area(
            "Question",
            placeholder="Ask about car sales, brands, states, years, or monthly trends.",
            height=100,
        )
        submitted = st.form_submit_button("Ask AI Analyst", width="stretch")
    if submitted:
        return question.strip()
    return None


def _handle_question(settings: Settings, question: str) -> None:
    if not question.strip():
        st.warning("Please enter a sales question.")
        return

    st.session_state.ai_messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    try:
        with st.spinner("Asking the backend AI analyst..."):
            result = get_analyst_service(settings.spring_boot_base_url, settings.ai_timeout_seconds).analyze_question(question)
    except (ApiClientError, ValueError) as error:
        render_backend_error(error)
        fallback = "The AI query could not be processed right now. Normal analytics remain available."
        st.session_state.ai_messages.append({"role": "assistant", "content": fallback})
        st.session_state.ai_followups = SUGGESTED_QUESTIONS[:3]
        st.session_state.ai_latest_result = {
            "question": question,
            "answer": fallback,
            "supports_visualization": False,
            "is_error": True,
            "key_findings": ["InsightIQ could not return a usable sales answer."],
            "visualization_note": "Charts are not available for this answer.",
            "raw_response_type": "error",
        }
        return

    render_ai_result(result.answer, result.supports_visualization, is_error=result.is_error)
    st.session_state.ai_messages.append({"role": "assistant", "content": result.answer})
    st.session_state.ai_followups = list(result.follow_up_suggestions) or SUGGESTED_QUESTIONS[:3]
    st.session_state.ai_latest_result = {
        "question": question,
        "answer": result.answer,
        "supports_visualization": result.supports_visualization,
        "is_error": result.is_error,
        "key_findings": list(result.key_findings),
        "visualization_note": result.visualization_note,
        "raw_response_type": result.raw_response_type,
    }


def _ensure_ai_state() -> None:
    if "ai_messages" not in st.session_state:
        st.session_state.ai_messages = [_welcome_message()]
    if "ai_followups" not in st.session_state:
        st.session_state.ai_followups = []
    if "ai_latest_result" not in st.session_state:
        st.session_state.ai_latest_result = None


def _reset_ai_state() -> None:
    st.session_state.ai_messages = [_welcome_message()]
    st.session_state.ai_followups = []
    st.session_state.ai_latest_result = None


def _welcome_message() -> dict[str, str]:
    return {
        "role": "assistant",
        "content": "Ask a sales question in plain English. I will show the answer and next questions here.",
    }

