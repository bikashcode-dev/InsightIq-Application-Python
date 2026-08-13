from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from visualization.common import PRIMARY_COLOR, apply_standard_layout


def horizontal_count_bar(frame: pd.DataFrame, label_field: str, title: str) -> go.Figure:
    visible = frame.head(10).sort_values("count", ascending=True)
    fig = px.bar(visible, x="count", y=label_field, orientation="h", color_discrete_sequence=[PRIMARY_COLOR])
    fig.update_xaxes(title_text="Sales count")
    fig.update_yaxes(title_text=None)
    return apply_standard_layout(fig, title)
