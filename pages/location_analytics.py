from __future__ import annotations

import streamlit as st

from analysis.location import build_location_insights, location_count_to_dataframe
from analysis.sales import add_count_share
from analysis.vehicle import ranking_summary, top_n_rows
from api.client import ApiClientError, InvalidApiResponseError, InvalidJsonError
from components.charts import render_chart
from components.metrics import metric_row
from components.states import render_backend_error, render_empty_state
from components.tables import render_dataframe
from config.settings import Settings
from utils.cache import clear_backend_cache, load_city_sales, load_state_sales
from utils.formatting import format_count
from utils.validation import DataValidationError
from visualization.location import horizontal_count_bar


def render(settings: Settings) -> None:
    st.subheader("Location Analytics")
    st.caption("Discover where your strongest sales markets are.")

    if st.button("Refresh location data", width="content"):
        clear_backend_cache()
        st.rerun()

    try:
        state_frame = add_count_share(
            location_count_to_dataframe(load_state_sales(settings.spring_boot_base_url, settings.api_timeout_seconds), "state")
        )
        city_frame = add_count_share(
            location_count_to_dataframe(load_city_sales(settings.spring_boot_base_url, settings.api_timeout_seconds), "city")
        )
    except (ApiClientError, InvalidApiResponseError, InvalidJsonError, DataValidationError, ValueError) as error:
        render_backend_error(error)
        return

    if state_frame.empty and city_frame.empty:
        render_empty_state(
            "No location sales mix is available.",
            "No state or city sales mix is available yet.",
        )
        return

    state_summary = ranking_summary(state_frame, "state")
    city_summary = ranking_summary(city_frame, "city")
    represented_total = max(state_summary["total_count"], city_summary["total_count"])

    metric_row(
        [
            ("States", format_count(state_summary["item_count"])),
            ("Cities", format_count(city_summary["item_count"])),
            ("Represented Sales", format_count(represented_total)),
            ("Top State", _ranking_metric(state_summary)),
            ("Top City", _ranking_metric(city_summary)),
        ]
    )

    state_left, city_right = st.columns([1, 1])
    with state_left:
        if state_frame.empty:
            render_empty_state("No state data available.", "State sales mix is not available yet.")
        else:
            render_chart(horizontal_count_bar(top_n_rows(state_frame, 10), "state", "State Performance"))
    with city_right:
        if city_frame.empty:
            render_empty_state("No city data available.", "City sales mix is not available yet.")
        else:
            render_chart(horizontal_count_bar(top_n_rows(city_frame, 10), "city", "City Performance"))

    st.markdown("### Geographic Insights")
    insights = build_location_insights(state_frame, city_frame)
    if insights:
        for insight in insights:
            st.write(f"- {insight}")
    else:
        render_empty_state("No geographic insights available yet.", "More complete location data is required.")

    with st.expander("Location sales details", expanded=False):
        tab_state, tab_city = st.tabs(["States", "Cities"])
        with tab_state:
            render_dataframe(_display_frame(state_frame))
        with tab_city:
            render_dataframe(_display_frame(city_frame))


def _ranking_metric(summary: dict) -> str:
    label = summary.get("top_label")
    count = summary.get("top_count")
    if label is None or count is None:
        return "--"
    return f"{label} / {format_count(count)}"


def _display_frame(frame):
    result = frame.copy()
    if "share" in result:
        result["share"] = result["share"].map(lambda value: f"{value:.1%}")
    return result
