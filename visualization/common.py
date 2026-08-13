from __future__ import annotations

import plotly.graph_objects as go


PLOT_TEMPLATE = "plotly_white"
PRIMARY_COLOR = "#2563eb"
ACCENT_COLOR = "#14b8a6"
SECONDARY_COLOR = "#7c3aed"
TEXT_COLOR = "#111827"
GRID_COLOR = "#e5e7eb"
COLOR_SEQUENCE = [PRIMARY_COLOR, ACCENT_COLOR, SECONDARY_COLOR, "#f59e0b", "#ef4444", "#64748b"]


def apply_standard_layout(fig: go.Figure, title: str | None = None) -> go.Figure:
    fig.update_layout(
        template=PLOT_TEMPLATE,
        title={"text": title, "x": 0.02, "xanchor": "left"} if title else None,
        margin={"l": 24, "r": 24, "t": 56 if title else 24, "b": 32},
        font={"family": "Inter, Segoe UI, Arial, sans-serif", "color": TEXT_COLOR},
        hovermode="x unified",
        paper_bgcolor="white",
        plot_bgcolor="white",
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor=GRID_COLOR)
    return fig
