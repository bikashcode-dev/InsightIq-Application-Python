from __future__ import annotations

import pytest

from analysis.payment import build_payment_insights, payment_count_to_dataframe, payment_summary
from utils.validation import DataValidationError


def test_payment_count_to_dataframe_ranks_and_calculates_share() -> None:
    frame = payment_count_to_dataframe(
        [
            {"paymentMode": "Cash", "count": 25},
            {"paymentMode": "Credit Card", "count": 75},
        ]
    )

    assert frame["paymentMode"].tolist() == ["Credit Card", "Cash"]
    assert round(float(frame["share"].sum()), 6) == 1.0
    assert frame.loc[0, "share"] == 0.75


def test_payment_summary_identifies_dominant_and_least_used_modes() -> None:
    frame = payment_count_to_dataframe(
        [
            {"paymentMode": "Cash", "count": 20},
            {"paymentMode": "UPI", "count": 5},
            {"paymentMode": "Credit Card", "count": 25},
        ]
    )

    summary = payment_summary(frame)

    assert summary["top_label"] == "Credit Card"
    assert summary["top_count"] == 25
    assert summary["least_label"] == "UPI"
    assert summary["least_count"] == 5
    assert summary["top_share"] == 0.5
    assert summary["top_two_share"] == 0.9


def test_payment_insights_are_factual() -> None:
    frame = payment_count_to_dataframe(
        [
            {"paymentMode": "Credit Card", "count": 75},
            {"paymentMode": "Cash", "count": 25},
        ]
    )

    insights = build_payment_insights(frame)

    assert "Dominant payment mode: Credit Card with 75 sales (75.0% share)." in insights
    assert "Least-used payment mode: Cash with 25 sales (25.0% share)." in insights
    assert "Payment mix includes 2 modes across 100 recorded sales." in insights


def test_payment_empty_dataset_returns_empty_summary_and_insights() -> None:
    frame = payment_count_to_dataframe([])

    assert payment_summary(frame)["top_label"] is None
    assert build_payment_insights(frame) == []


def test_payment_missing_required_field_is_rejected() -> None:
    with pytest.raises(DataValidationError):
        payment_count_to_dataframe([{"paymentMode": "Cash"}])


def test_payment_invalid_numeric_value_is_rejected() -> None:
    with pytest.raises(DataValidationError):
        payment_count_to_dataframe([{"paymentMode": "Cash", "count": "abc"}])


def test_payment_negative_count_is_rejected() -> None:
    with pytest.raises(DataValidationError, match="cannot be negative"):
        payment_count_to_dataframe([{"paymentMode": "Cash", "count": -1}])


def test_payment_zero_total_edge_case_does_not_divide_by_zero() -> None:
    frame = payment_count_to_dataframe(
        [
            {"paymentMode": "Cash", "count": 0},
            {"paymentMode": "Credit Card", "count": 0},
        ]
    )

    summary = payment_summary(frame)

    assert float(frame["share"].sum()) == 0.0
    assert summary["top_share"] == 0.0
    assert build_payment_insights(frame) == ["Payment modes are present, but total recorded payment count is zero."]
