from __future__ import annotations

from typing import Any

import pandas as pd


def latest_year_comparison(summary: dict[str, Any]) -> dict[str, Any]:
    return {
        "latest_year": summary.get("latest_year"),
        "latest_year_count": summary.get("latest_year_count"),
        "previous_year": summary.get("previous_year"),
        "previous_year_count": summary.get("previous_year_count"),
        "change": summary.get("year_over_year_change"),
        "pct": summary.get("year_over_year_pct"),
    }


def build_overview_insights(
    yearly_summary: dict[str, Any],
    brand_frame: pd.DataFrame,
    state_frame: pd.DataFrame,
    fuel_frame: pd.DataFrame,
) -> list[str]:
    insights: list[str] = []
    best_year = yearly_summary.get("best_year")
    latest_year = yearly_summary.get("latest_year")
    latest_count = yearly_summary.get("latest_year_count")
    previous_count = yearly_summary.get("previous_year_count")
    change = yearly_summary.get("year_over_year_change")
    pct = yearly_summary.get("year_over_year_pct")

    if best_year is not None:
        insights.append(f"Strongest sales year is {best_year}.")
    if latest_year is not None and latest_count is not None:
        insights.append(f"Latest year {latest_year} has {int(latest_count):,} sales.")
    if change is not None and previous_count:
        direction = "up" if change >= 0 else "down"
        insights.append(f"Latest year is {direction} {abs(int(change)):,} sales year over year ({pct:.1%}).")

    for insight in (
        _top_count_insight(brand_frame, "brand", "Leading brand"),
        _top_count_insight(state_frame, "state", "Leading state"),
        _top_count_insight(fuel_frame, "fuelType", "Dominant fuel type"),
    ):
        if insight:
            insights.append(insight)
    return insights


def _top_count_insight(frame: pd.DataFrame, label_field: str, label: str) -> str | None:
    if frame.empty or label_field not in frame or "count" not in frame:
        return None
    top = frame.iloc[0]
    return f"{label}: {top[label_field]} with {int(top['count']):,} sales."
