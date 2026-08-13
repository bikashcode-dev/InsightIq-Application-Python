from __future__ import annotations

import streamlit as st

from analysis.sales import add_count_share
from analysis.vehicle import build_vehicle_insights, count_rows_to_dataframe, parse_average_price, ranking_summary, top_n_rows
from api.client import ApiClientError, InvalidApiResponseError, InvalidJsonError
from components.charts import render_chart
from components.metrics import metric_row
from components.states import render_backend_error, render_empty_state
from components.tables import render_dataframe
from config.settings import Settings
from utils.cache import clear_backend_cache, load_average_price, load_brand_sales, load_fuel_sales, load_model_sales
from utils.formatting import format_count, format_currency_inr
from utils.validation import DataValidationError
from visualization.payment import distribution_donut
from visualization.vehicle import horizontal_count_bar


def render(settings: Settings) -> None:
    st.subheader("Vehicle Analytics")
    st.caption("Explore which brands, models, and fuel types drive sales.")

    if st.button("Refresh vehicle data", width="content"):
        clear_backend_cache()
        st.rerun()

    try:
        brand_frame = add_count_share(
            count_rows_to_dataframe(load_brand_sales(settings.spring_boot_base_url, settings.api_timeout_seconds), "brand")
        )
        model_frame = add_count_share(
            count_rows_to_dataframe(load_model_sales(settings.spring_boot_base_url, settings.api_timeout_seconds), "model")
        )
        fuel_frame = add_count_share(
            count_rows_to_dataframe(load_fuel_sales(settings.spring_boot_base_url, settings.api_timeout_seconds), "fuelType")
        )
        average_price = parse_average_price(load_average_price(settings.spring_boot_base_url, settings.api_timeout_seconds))
    except (ApiClientError, InvalidApiResponseError, InvalidJsonError, DataValidationError, ValueError) as error:
        render_backend_error(error)
        return

    if brand_frame.empty and model_frame.empty and fuel_frame.empty:
        render_empty_state(
            "No vehicle sales mix is available.",
            "No brand, model, or fuel sales mix is available yet.",
        )
        return

    brand_summary = ranking_summary(brand_frame, "brand")
    model_summary = ranking_summary(model_frame, "model")
    fuel_summary = ranking_summary(fuel_frame, "fuelType")

    metric_row(
        [
            ("Brands", format_count(brand_summary["item_count"])),
            ("Models", format_count(model_summary["item_count"])),
            ("Average Price", format_currency_inr(average_price)),
            ("Leading Brand", _ranking_metric(brand_summary)),
            ("Dominant Fuel", _ranking_metric(fuel_summary)),
        ]
    )

    brand_left, fuel_right = st.columns([1.25, 1])
    with brand_left:
        if brand_frame.empty:
            render_empty_state("No brand data available.", "Brand sales mix is not available yet.")
        else:
            render_chart(horizontal_count_bar(top_n_rows(brand_frame, 8), "brand", "Brand Ranking"))
    with fuel_right:
        if fuel_frame.empty:
            render_empty_state("No fuel data available.", "Fuel sales mix is not available yet.")
        else:
            render_chart(distribution_donut(fuel_frame, "fuelType", "Fuel Distribution"))

    st.markdown("### Model Analysis")
    if model_frame.empty:
        render_empty_state("No model data available.", "Model sales mix is not available yet.")
    else:
        render_chart(horizontal_count_bar(top_n_rows(model_frame, 12), "model", "Top Models"))

    st.markdown("### Vehicle Insights")
    insights = build_vehicle_insights(brand_frame, model_frame, fuel_frame)
    if insights:
        for insight in insights:
            st.write(f"- {insight}")
    else:
        render_empty_state("No vehicle insights available yet.", "More complete vehicle sales data is required.")

    with st.expander("Vehicle sales details", expanded=False):
        tab_brand, tab_model, tab_fuel = st.tabs(["Brands", "Models", "Fuel"])
        with tab_brand:
            render_dataframe(_display_frame(brand_frame))
        with tab_model:
            render_dataframe(_display_frame(model_frame))
        with tab_fuel:
            render_dataframe(_display_frame(fuel_frame))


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
