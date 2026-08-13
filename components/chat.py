from __future__ import annotations

from typing import Any

import streamlit as st


def render_chat_history(messages: list[dict[str, str]]) -> None:
    for message in messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def render_suggested_questions(questions: list[str] | tuple[str, ...], *, key_prefix: str = "ai-suggestion") -> str | None:
    st.markdown("#### Explore next")
    visible_questions = list(questions[:3])
    if not visible_questions:
        return None
    columns = st.columns(len(visible_questions))
    for index, question in enumerate(visible_questions):
        if columns[index].button(question, key=f"{key_prefix}-{index}", width="stretch"):
            return question
    return None


def render_ai_result(answer: str, supports_visualization: bool = False, *, is_error: bool = False) -> None:
    with st.chat_message("assistant"):
        if is_error:
            st.error(answer)
        else:
            st.markdown(answer)
        if not supports_visualization:
            st.caption("Charts are not available for this answer.")


def render_ai_workspace_result(result: dict[str, Any] | None) -> None:
    st.markdown("### Analytical Workspace")
    if not result:
        st.info("Submit a sales question to start the AI analysis.")
        return

    st.markdown("#### Question")
    st.write(result["question"])

    st.markdown("#### AI Answer")
    if result.get("is_error"):
        st.error(str(result["answer"]))
    else:
        st.write(result["answer"])

    st.markdown("#### What This Means")
    findings = result.get("key_findings") or []
    if result.get("is_error"):
        st.write("InsightIQ could not return a usable sales answer.")
    elif findings:
        for finding in findings:
            st.write(f"- {finding}")
    else:
        st.write("No key takeaway is available for this answer yet.")

    st.caption(str(result.get("visualization_note", "Charts are unavailable for the current backend response.")))


def render_ai_foundation_note() -> None:
    st.info("Ask InsightIQ questions about your sales data in natural language.")
