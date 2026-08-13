from __future__ import annotations

import pandas as pd

from analysis.vehicle import count_rows_to_dataframe, ranking_summary, top_n_rows


location_count_to_dataframe = count_rows_to_dataframe


def build_location_insights(state_frame: pd.DataFrame, city_frame: pd.DataFrame) -> list[str]:
    insights: list[str] = []
    for frame, field, label in (
        (state_frame, "state", "Leading state"),
        (city_frame, "city", "Leading city"),
    ):
        summary = ranking_summary(frame, field)
        if summary["top_label"] is not None and summary["top_count"] is not None:
            share = _share(summary["top_count"], summary["total_count"])
            insights.append(f"{label}: {summary['top_label']} with {summary['top_count']:,} sales ({share:.1%} share).")
    if not state_frame.empty:
        top_states = top_n_rows(state_frame, 3)
        share = _share(int(top_states["count"].sum()), int(state_frame["count"].sum()))
        insights.append(f"Top 3 states represent {share:.1%} of state-level sales.")
    if not city_frame.empty:
        top_cities = top_n_rows(city_frame, 3)
        share = _share(int(top_cities["count"].sum()), int(city_frame["count"].sum()))
        insights.append(f"Top 3 cities represent {share:.1%} of city-level sales.")
    if not state_frame.empty and not city_frame.empty:
        insights.append(f"Coverage includes {len(state_frame):,} states and {len(city_frame):,} cities.")
    return insights


def _share(count: int, total: int) -> float:
    return count / total if total else 0.0
