from __future__ import annotations

import pandas as pd

from analysis.vehicle import build_vehicle_insights, top_n_rows


def test_top_n_rows_limits_without_mutating_order() -> None:
    frame = pd.DataFrame(
        [
            {"brand": "A", "count": 5},
            {"brand": "B", "count": 4},
            {"brand": "C", "count": 3},
        ]
    )

    result = top_n_rows(frame, 2)

    assert result.to_dict("records") == [{"brand": "A", "count": 5}, {"brand": "B", "count": 4}]


def test_build_vehicle_insights_uses_real_ranked_counts() -> None:
    insights = build_vehicle_insights(
        pd.DataFrame([{"brand": "Mahindra", "count": 72}, {"brand": "Toyota", "count": 71}]),
        pd.DataFrame([{"model": "City", "count": 30}, {"model": "Hector", "count": 29}]),
        pd.DataFrame([{"fuelType": "CNG", "count": 133}, {"fuelType": "Diesel", "count": 130}]),
    )

    assert "Leading brand: Mahindra with 72 sales (50.3% share)." in insights
    assert "Leading model: City with 30 sales (50.8% share)." in insights
    assert "Dominant fuel type: CNG with 133 sales (50.6% share)." in insights
    assert "Vehicle mix covers 2 brands and 2 models." in insights


def test_build_vehicle_insights_handles_empty_data() -> None:
    insights = build_vehicle_insights(
        pd.DataFrame(columns=["brand", "count"]),
        pd.DataFrame(columns=["model", "count"]),
        pd.DataFrame(columns=["fuelType", "count"]),
    )

    assert insights == []
