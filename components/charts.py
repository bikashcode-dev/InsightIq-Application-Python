from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st


def render_chart(fig: go.Figure) -> None:
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
