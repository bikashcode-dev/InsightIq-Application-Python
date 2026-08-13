from __future__ import annotations

import pandas as pd
import streamlit as st


def render_dataframe(frame: pd.DataFrame) -> None:
    st.dataframe(frame, width="stretch", hide_index=True)
