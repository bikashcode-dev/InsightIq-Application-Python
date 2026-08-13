from __future__ import annotations

import streamlit as st

from components.states import render_planned_state


def render() -> None:
    st.subheader("Customer Insights")
    render_planned_state(
        "Customer insights are coming soon.",
        "Privacy-safe customer aggregates are not yet available.",
    )
