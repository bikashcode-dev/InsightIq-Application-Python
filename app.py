from __future__ import annotations

import logging

import streamlit as st

from config.settings import get_settings
from pages import (
    ai_analyst,
    customer_insights,
    data_explorer,
    location_analytics,
    overview,
    payment_analytics,
    reports,
    sales_analytics,
    settings as settings_page,
    vehicle_analytics,
)


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
st.set_page_config(page_title="InsightIQ", page_icon="IIQ", layout="wide")

APP_CSS = """
<style>
:root {
  --insight-border: #e5e7eb;
  --insight-muted: #6b7280;
}
.block-container {
  padding-top: 1.5rem;
  padding-bottom: 2.5rem;
  max-width: 1180px;
}
[data-testid="stSidebar"] {
  background: #f8fafc;
  border-right: 1px solid var(--insight-border);
}
h1, h2, h3 {
  letter-spacing: 0;
}
.stMetric {
  background: #ffffff;
  border: 1px solid var(--insight-border);
  border-radius: 8px;
  padding: 0.85rem 1rem;
}
[data-testid="stMetricLabel"] {
  white-space: normal;
  overflow: visible;
  text-overflow: clip;
  line-height: 1.2;
  min-height: 2.4em;
}
[data-testid="stMetricValue"] {
  white-space: normal;
  overflow-wrap: anywhere;
  line-height: 1.15;
}
</style>
"""

PAGES = {
    "Executive Overview": lambda settings: overview.render(settings),
    "Sales Analytics": lambda settings: sales_analytics.render(settings),
    "Vehicle Analytics": lambda settings: vehicle_analytics.render(settings),
    "Location Analytics": lambda settings: location_analytics.render(settings),
    "Payment Analytics": lambda settings: payment_analytics.render(settings),
    "Customer Insights": lambda settings: customer_insights.render(),
    "AI Analyst": lambda settings: ai_analyst.render(settings),
    "Reports & Insights": lambda settings: reports.render(),
    "Data Explorer": lambda settings: data_explorer.render(),
    "Settings": lambda settings: settings_page.render(settings),
}


def main() -> None:
    st.markdown(APP_CSS, unsafe_allow_html=True)
    settings = get_settings()

    with st.sidebar:
        st.title("InsightIQ")
        st.caption("Car Sales Intelligence")
        selected_page = st.radio("Navigation", list(PAGES.keys()), label_visibility="collapsed")

    st.title("InsightIQ")
    st.caption("Sales intelligence workspace for performance, trends, and business insights.")
    PAGES[selected_page](settings)


if __name__ == "__main__":
    main()
