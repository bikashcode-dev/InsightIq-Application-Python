from __future__ import annotations

import streamlit as st


def year_selector(years: list[int], label: str = "Year") -> int | None:
    if not years:
        return None
    return st.selectbox(label, options=years, index=len(years) - 1)
