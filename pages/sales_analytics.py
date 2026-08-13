from __future__ import annotations

import pandas as pd
import streamlit as st

from analysis.sales import (
    monthly_sales_to_dataframe,
    parse_total_sales,
    summarize_monthly_sales,
    summarize_yearly_sales,
    yearly_sales_to_dataframe,
)
from analysis.vehicle import parse_average_price
from api.client import ApiClientError, InvalidApiResponseError, InvalidJsonError
from components.charts import render_chart
from components.metrics import metric_row
from components.states import render_backend_error, render_empty_state
from components.tables import render_dataframe
from config.settings import Settings
from utils.cache import clear_backend_cache, load_average_price, load_monthly_sales, load_total_sales, load_yearly_sales_response
from utils.formatting import format_count, format_currency_inr
from utils.validation import DataValidationError
from visualization.sales import count_comparison_bar, monthly_sales_line, yearly_sales_bar


def render(settings: Settings) -> None:
    st.subheader("Sales Analytics")
    st.caption("Understand sales trends, seasonality, and year-over-year performance.")

    if st.button("Refresh sales data", width="content"):
        clear_backend_cache()
        st.rerun()

    try:
        yearly_response = load_yearly_sales_response(settings.spring_boot_base_url, settings.api_timeout_seconds)
        yearly_frame = yearly_sales_to_dataframe(yearly_response.data)
        total_sales = parse_total_sales(load_total_sales(settings.spring_boot_base_url, settings.api_timeout_seconds))
        average_price = parse_average_price(load_average_price(settings.spring_boot_base_url, settings.api_timeout_seconds))
    except (ApiClientError, InvalidApiResponseError, InvalidJsonError, DataValidationError, ValueError) as error:
        render_backend_error(error)
        return

    if yearly_frame.empty:
        render_empty_state(
            "No yearly sales data is available.",
            "No yearly sales records are available yet.",
        )
        return

    yearly_summary = summarize_yearly_sales(yearly_frame)
    years = [int(year) for year in yearly_frame["year"].tolist()]
    selected_year = st.selectbox("Year", years, index=len(years) - 1)

    try:
        monthly_data = load_monthly_sales(settings.spring_boot_base_url, settings.api_timeout_seconds, selected_year)
        monthly_frame = monthly_sales_to_dataframe(monthly_data)
    except (ApiClientError, InvalidApiResponseError, InvalidJsonError, DataValidationError, ValueError) as error:
        render_backend_error(error)
        return

    monthly_summary = summarize_monthly_sales(monthly_frame)
    metric_row(
        [
            ("Total Sales", format_count(total_sales)),
            ("Average Price", format_currency_inr(average_price)),
            ("Latest Year", format_count(yearly_summary["latest_year"])),
            ("Peak Month", _month_metric(monthly_summary["peak_month"], monthly_summary["peak_month_count"])),
        ]
    )

    left, right = st.columns([1.15, 1])
    with left:
        render_chart(yearly_sales_bar(yearly_frame))
    with right:
        if monthly_frame.empty:
            render_empty_state(
                "No monthly sales data for the selected year.",
                "Only available recorded months are shown when monthly data exists.",
            )
        else:
            st.caption(f"{len(monthly_frame)} recorded months available.")
            render_chart(monthly_sales_line(monthly_frame, f"Monthly Sales - {selected_year}"))

    comparison_frame = _comparison_frame(yearly_summary)
    if not comparison_frame.empty:
        render_chart(count_comparison_bar(comparison_frame, "period", "Latest Year Comparison"))

    with st.expander("Sales data preview", expanded=False):
        render_dataframe(yearly_frame)


def _month_metric(month: int | None, count: int | None) -> str:
    if month is None or count is None:
        return "--"
    return f"{_month_label(month)} / {format_count(count)}"


def _month_label(month: int) -> str:
    labels = {
        1: "Jan",
        2: "Feb",
        3: "Mar",
        4: "Apr",
        5: "May",
        6: "Jun",
        7: "Jul",
        8: "Aug",
        9: "Sep",
        10: "Oct",
        11: "Nov",
        12: "Dec",
    }
    return labels.get(month, str(month))


def _comparison_frame(summary: dict) -> pd.DataFrame:
    if summary["previous_year"] is None or summary["previous_year_count"] is None:
        return pd.DataFrame(columns=["period", "count"])
    return pd.DataFrame(
        [
            {"period": str(summary["previous_year"]), "count": summary["previous_year_count"]},
            {"period": str(summary["latest_year"]), "count": summary["latest_year_count"]},
        ]
    )
