from __future__ import annotations

import pandas as pd
import pytest

from analysis.location import build_location_insights, location_count_to_dataframe
from analysis.sales import add_count_share
from analysis.vehicle import top_n_rows
from utils.validation import DataValidationError


def test_location_count_to_dataframe_sorts_rankings() -> None:
    frame = location_count_to_dataframe(
        [{"state": "B", "count": 2}, {"state": "A", "count": 5}],
        "state",
    )

    assert frame.to_dict("records") == [{"state": "A", "count": 5}, {"state": "B", "count": 2}]


def test_location_share_calculation_and_top_n() -> None:
    frame = add_count_share(
        location_count_to_dataframe(
            [{"city": "A", "count": 6}, {"city": "B", "count": 3}, {"city": "C", "count": 1}],
            "city",
        )
    )

    assert round(float(frame["share"].sum()), 6) == 1.0
    assert top_n_rows(frame, 2)["city"].tolist() == ["A", "B"]


def test_location_insights_use_state_and_city_data() -> None:
    insights = build_location_insights(
        pd.DataFrame([{"state": "West Bengal", "count": 64}, {"state": "Tamil Nadu", "count": 57}]),
        pd.DataFrame([{"city": "Kolkata", "count": 64}, {"city": "Chennai", "count": 57}]),
    )

    assert "Leading state: West Bengal with 64 sales (52.9% share)." in insights
    assert "Leading city: Kolkata with 64 sales (52.9% share)." in insights
    assert "Coverage includes 2 states and 2 cities." in insights


def test_location_insights_handles_empty_data() -> None:
    assert build_location_insights(
        pd.DataFrame(columns=["state", "count"]),
        pd.DataFrame(columns=["city", "count"]),
    ) == []


def test_location_count_to_dataframe_rejects_missing_fields() -> None:
    with pytest.raises(DataValidationError):
        location_count_to_dataframe([{"state": "A"}], "state")
