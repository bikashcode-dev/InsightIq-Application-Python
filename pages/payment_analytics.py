from __future__ import annotations

import streamlit as st

from analysis.payment import build_payment_insights, payment_count_to_dataframe, payment_summary
from analysis.vehicle import top_n_rows
from api.client import ApiClientError, InvalidApiResponseError, InvalidJsonError
from components.charts import render_chart
from components.metrics import metric_row
from components.states import render_backend_error, render_empty_state
from components.tables import render_dataframe
from config.settings import Settings
from utils.cache import clear_backend_cache, load_payment_sales
from utils.formatting import format_count
from utils.validation import DataValidationError
from visualization.payment import payment_share_donut
from visualization.vehicle import horizontal_count_bar


def render(settings: Settings) -> None:
    st.subheader("Payment Analytics")
    st.caption("Understand how customers are paying for sold vehicles.")

    if st.button("Refresh payment data", width="content"):
        clear_backend_cache()
        st.rerun()

    try:
        payment_frame = payment_count_to_dataframe(
            load_payment_sales(settings.spring_boot_base_url, settings.api_timeout_seconds)
        )
    except (ApiClientError, InvalidApiResponseError, InvalidJsonError, DataValidationError, ValueError) as error:
        render_backend_error(error)
        return

    if payment_frame.empty:
        render_empty_state(
            "No payment-mode data is available.",
            "No payment mix is available yet.",
        )
        return

    summary = payment_summary(payment_frame)
    metric_row(
        [
            ("Payment Modes", format_count(summary["item_count"])),
            ("Dominant Mode", _mode_metric(summary["top_label"], summary["top_count"])),
            ("Dominant Share", _percent(summary["top_share"])),
            ("Least Used Mode", _mode_metric(summary["least_label"], summary["least_count"])),
            ("Top 2 Share", _percent(summary["top_two_share"])),
        ]
    )

    distribution_left, ranking_right = st.columns([1, 1.15])
    with distribution_left:
        render_chart(payment_share_donut(payment_frame))
    with ranking_right:
        render_chart(horizontal_count_bar(top_n_rows(payment_frame, 8), "paymentMode", "Payment Mode Ranking"))

    st.markdown("### Payment Share")
    render_dataframe(_display_frame(payment_frame))

    st.markdown("### Payment Insights")
    insights = build_payment_insights(payment_frame)
    if insights:
        for insight in insights:
            st.write(f"- {insight}")
    else:
        render_empty_state("No payment insights available yet.", "More complete payment data is required.")

    st.caption("Coming later: payment revenue, payment trends, payment-wise average price, and customer segmentation.")


def _mode_metric(label, count) -> str:
    if label is None or count is None:
        return "--"
    return f"{label} / {format_count(count)}"


def _percent(value) -> str:
    if value is None:
        return "--"
    return f"{value:.1%}"


def _display_frame(frame):
    result = frame.copy()
    if "share" in result:
        result["share"] = result["share"].map(lambda value: f"{value:.1%}")
    return result
