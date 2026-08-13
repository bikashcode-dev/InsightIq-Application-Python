from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from visualization.common import ACCENT_COLOR, COLOR_SEQUENCE, PRIMARY_COLOR, apply_standard_layout


def yearly_sales_bar(frame: pd.DataFrame) -> go.Figure:
    fig = px.bar(frame, x="year", y="count", text="count", color_discrete_sequence=[PRIMARY_COLOR])
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(type="category", title_text="Year")
    fig.update_yaxes(title_text="Sales count")
    return apply_standard_layout(fig, "Yearly Sales")


def monthly_sales_line(frame: pd.DataFrame, title: str) -> go.Figure:
    visible = frame.copy()
    visible["monthLabel"] = visible["month"].map(_month_label)
    fig = px.line(visible, x="monthLabel", y="count", markers=True, color_discrete_sequence=[ACCENT_COLOR])
    fig.update_traces(line={"width": 3}, marker={"size": 8})
    fig.update_xaxes(title_text="Month")
    fig.update_yaxes(title_text="Sales count")
    return apply_standard_layout(fig, title)


def count_comparison_bar(frame: pd.DataFrame, x_field: str, title: str) -> go.Figure:
    fig = px.bar(frame, x=x_field, y="count", text="count", color=x_field, color_discrete_sequence=COLOR_SEQUENCE)
    fig.update_traces(textposition="outside", cliponaxis=False, showlegend=False)
    fig.update_xaxes(type="category", title_text=None)
    fig.update_yaxes(title_text="Sales count")
    return apply_standard_layout(fig, title)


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
    return labels.get(int(month), str(month))
