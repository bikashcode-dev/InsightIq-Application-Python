from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from visualization.common import COLOR_SEQUENCE, apply_standard_layout


def payment_share_donut(frame: pd.DataFrame) -> go.Figure:
    fig = px.pie(frame, names="paymentMode", values="count", hole=0.58, color_discrete_sequence=COLOR_SEQUENCE)
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return apply_standard_layout(fig, "Payment Mode Share")


def distribution_donut(frame: pd.DataFrame, label_field: str, title: str) -> go.Figure:
    fig = px.pie(
        frame.head(8),
        names=label_field,
        values="count",
        hole=0.58,
        color_discrete_sequence=COLOR_SEQUENCE,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return apply_standard_layout(fig, title)
