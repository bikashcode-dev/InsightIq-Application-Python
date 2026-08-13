from __future__ import annotations

import streamlit as st

from components.states import render_planned_state


def render() -> None:
    st.subheader("Reports & Insights")
    render_planned_state("Turn your sales data into clear business findings.", "Saved business reports are coming soon.")
