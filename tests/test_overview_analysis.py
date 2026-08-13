from __future__ import annotations

import pandas as pd

from analysis.overview import build_overview_insights, latest_year_comparison


def test_latest_year_comparison_extracts_supported_fields() -> None:
    comparison = latest_year_comparison(
        {
            "latest_year": 2024,
            "latest_year_count": 12,
            "previous_year": 2023,
            "previous_year_count": 10,
            "year_over_year_change": 2,
            "year_over_year_pct": 0.2,
        }
    )

    assert comparison == {
        "latest_year": 2024,
        "latest_year_count": 12,
        "previous_year": 2023,
        "previous_year_count": 10,
        "change": 2,
        "pct": 0.2,
    }


def test_build_overview_insights_uses_only_available_data() -> None:
    insights = build_overview_insights(
        {
            "best_year": 2024,
            "latest_year": 2024,
            "latest_year_count": 12,
            "previous_year_count": 10,
            "year_over_year_change": 2,
            "year_over_year_pct": 0.2,
        },
        pd.DataFrame([{"brand": "Toyota", "count": 5}]),
        pd.DataFrame([{"state": "Maharashtra", "count": 4}]),
        pd.DataFrame([{"fuelType": "Petrol", "count": 8}]),
    )

    assert "Strongest sales year is 2024." in insights
    assert "Leading brand: Toyota with 5 sales." in insights
    assert "Leading state: Maharashtra with 4 sales." in insights
    assert "Dominant fuel type: Petrol with 8 sales." in insights


def test_build_overview_insights_handles_empty_optional_frames() -> None:
    insights = build_overview_insights(
        {
            "best_year": None,
            "latest_year": None,
            "latest_year_count": None,
            "previous_year_count": None,
            "year_over_year_change": None,
            "year_over_year_pct": None,
        },
        pd.DataFrame(columns=["brand", "count"]),
        pd.DataFrame(columns=["state", "count"]),
        pd.DataFrame(columns=["fuelType", "count"]),
    )

    assert insights == []
