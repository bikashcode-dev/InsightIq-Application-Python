from __future__ import annotations

import pandas as pd
import streamlit as st

from analysis.overview import build_overview_insights, latest_year_comparison
from analysis.payment import payment_count_to_dataframe
from analysis.sales import parse_total_sales, summarize_yearly_sales, yearly_sales_to_dataframe
from analysis.vehicle import count_rows_to_dataframe, parse_average_price, ranking_summary
from api.client import ApiClientError, InvalidApiResponseError, InvalidJsonError
from components.charts import render_chart
from components.metrics import metric_row
from components.states import render_backend_error, render_empty_state
from config.settings import Settings
from utils.cache import (
    load_average_price,
    load_brand_sales,
    load_fuel_sales,
    load_payment_sales,
    load_state_sales,
    load_total_sales,
    load_yearly_sales_response,
)
from utils.formatting import format_count, format_currency_inr
from utils.validation import DataValidationError
from visualization.payment import distribution_donut
from visualization.sales import count_comparison_bar, yearly_sales_bar
from visualization.vehicle import horizontal_count_bar


def render(settings: Settings) -> None:
    st.subheader("Executive Dashboard")
    st.caption("Understand sales performance, trends, and key business insights.")

    try:
        api_response = load_yearly_sales_response(settings.spring_boot_base_url, settings.api_timeout_seconds)
        frame = yearly_sales_to_dataframe(api_response.data)
    except (ApiClientError, InvalidApiResponseError, InvalidJsonError, DataValidationError, ValueError) as error:
        st.metric("Status", "Disconnected")
        render_backend_error(error)
        return

    if frame.empty:
        render_empty_state(
            "No sales data is available for the Overview.",
            "No yearly sales records are available yet.",
        )
        return

    _render_executive_sections(settings, frame)


def _render_executive_sections(settings: Settings, yearly_frame: pd.DataFrame) -> None:
    try:
        total_sales = parse_total_sales(load_total_sales(settings.spring_boot_base_url, settings.api_timeout_seconds))
        average_price = parse_average_price(load_average_price(settings.spring_boot_base_url, settings.api_timeout_seconds))
        brand_frame = count_rows_to_dataframe(load_brand_sales(settings.spring_boot_base_url, settings.api_timeout_seconds), "brand")
        state_frame = count_rows_to_dataframe(load_state_sales(settings.spring_boot_base_url, settings.api_timeout_seconds), "state")
        fuel_frame = count_rows_to_dataframe(load_fuel_sales(settings.spring_boot_base_url, settings.api_timeout_seconds), "fuelType")
        payment_frame = payment_count_to_dataframe(load_payment_sales(settings.spring_boot_base_url, settings.api_timeout_seconds))
    except (ApiClientError, InvalidApiResponseError, InvalidJsonError, DataValidationError, ValueError) as error:
        render_backend_error(error)
        return

    yearly_summary = summarize_yearly_sales(yearly_frame)
    brand_summary = ranking_summary(brand_frame, "brand")
    state_summary = ranking_summary(state_frame, "state")
    comparison = latest_year_comparison(yearly_summary)

    metric_row(
        [
            ("Total Sales", format_count(total_sales)),
            ("Average Price", format_currency_inr(average_price)),
            ("Latest Year Sales", _latest_year_metric(comparison)),
            ("Top Brand", _ranking_metric(brand_summary)),
            ("Top State", _ranking_metric(state_summary)),
        ]
    )

    trend_left, trend_right = st.columns([1.25, 1])
    with trend_left:
        render_chart(yearly_sales_bar(yearly_frame))
    with trend_right:
        comparison_frame = _comparison_frame(comparison)
        if comparison_frame.empty:
            render_empty_state("Year comparison is unavailable.", "At least two years are required for a comparison.")
        else:
            render_chart(count_comparison_bar(comparison_frame, "period", "Latest Year Comparison"))

    st.markdown("### Business Snapshot")
    snapshot_cols = st.columns(3)
    with snapshot_cols[0]:
        if brand_frame.empty:
            render_empty_state("No brand ranking available.", "Brand sales mix is not available yet.")
        else:
            render_chart(horizontal_count_bar(brand_frame.head(5), "brand", "Top Brands"))
    with snapshot_cols[1]:
        if state_frame.empty:
            render_empty_state("No state ranking available.", "State sales mix is not available yet.")
        else:
            render_chart(horizontal_count_bar(state_frame.head(5), "state", "Top States"))
    with snapshot_cols[2]:
        if fuel_frame.empty:
            render_empty_state("No fuel mix available.", "Fuel sales mix is not available yet.")
        else:
            render_chart(distribution_donut(fuel_frame, "fuelType", "Fuel Mix"))

    if not payment_frame.empty:
        with st.expander("Payment mix", expanded=False):
            render_chart(distribution_donut(payment_frame, "paymentMode", "Payment Mix"))

    st.markdown("### Key Insights")
    insights = build_overview_insights(yearly_summary, brand_frame, state_frame, fuel_frame)
    if insights:
        for insight in insights:
            st.write(f"- {insight}")
    else:
        render_empty_state("No insights available yet.", "More complete sales data is required.")

    st.markdown("### Explore Next")
    st.info("Ask InsightIQ from the AI Analyst page for natural-language questions such as: Compare 2023 and 2024.")


def _latest_year_metric(comparison: dict) -> str:
    year = comparison.get("latest_year")
    count = comparison.get("latest_year_count")
    if year is None or count is None:
        return "--"
    return f"{year} / {format_count(count)}"


def _ranking_metric(summary: dict) -> str:
    label = summary.get("top_label")
    count = summary.get("top_count")
    if label is None or count is None:
        return "--"
    return f"{label} / {format_count(count)}"


def _comparison_frame(comparison: dict) -> pd.DataFrame:
    if comparison.get("previous_year") is None or comparison.get("previous_year_count") is None:
        return pd.DataFrame(columns=["period", "count"])
    return pd.DataFrame(
        [
            {"period": str(comparison["previous_year"]), "count": comparison["previous_year_count"]},
            {"period": str(comparison["latest_year"]), "count": comparison["latest_year_count"]},
        ]
    )
