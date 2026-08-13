from __future__ import annotations

import streamlit as st

from components.states import render_planned_state


def render() -> None:
    st.subheader("Data Explorer")
    render_planned_state(
        "Detailed record exploration is coming soon.",
        "Record-level data is not currently available.",
    )
