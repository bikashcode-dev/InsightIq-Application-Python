from __future__ import annotations

import pytest

from analysis.sales import (
    add_count_share,
    monthly_sales_to_dataframe,
    parse_total_sales,
    summarize_monthly_sales,
    summarize_yearly_sales,
    yearly_sales_to_dataframe,
)
from utils.validation import DataValidationError


def test_yearly_sales_to_dataframe_sorts_and_types() -> None:
    frame = yearly_sales_to_dataframe([
        {"year": 2024, "count": 3},
        {"year": 2023, "count": 2},
    ])

    assert frame["year"].tolist() == [2023, 2024]
    assert frame["count"].tolist() == [2, 3]
    assert str(frame["count"].dtype) == "Int64"


def test_yearly_sales_empty_dataset_has_expected_columns() -> None:
    frame = yearly_sales_to_dataframe([])

    assert frame.empty
    assert frame.columns.tolist() == ["year", "count"]


def test_yearly_sales_summary() -> None:
    frame = yearly_sales_to_dataframe([
        {"year": 2023, "count": 2},
        {"year": 2024, "count": 5},
    ])

    assert summarize_yearly_sales(frame) == {
        "total_sales": 7,
        "average_sales": 3.5,
        "year_count": 2,
        "best_year": 2024,
        "latest_year": 2024,
        "previous_year": 2023,
        "latest_year_count": 5,
        "previous_year_count": 2,
        "year_over_year_change": 3,
        "year_over_year_pct": 1.5,
    }


def test_yearly_sales_rejects_missing_fields() -> None:
    with pytest.raises(DataValidationError):
        yearly_sales_to_dataframe([{"year": 2024}])


def test_yearly_sales_rejects_invalid_numeric_values() -> None:
    with pytest.raises(DataValidationError):
        yearly_sales_to_dataframe([{"year": 2024, "count": "not-a-number"}])


def test_monthly_sales_summary_identifies_peak_and_lowest_months() -> None:
    frame = monthly_sales_to_dataframe([
        {"month": 2, "count": 4},
        {"month": 1, "count": 10},
        {"month": 3, "count": 2},
    ])

    assert frame["month"].tolist() == [1, 2, 3]
    assert summarize_monthly_sales(frame) == {
        "total_sales": 16,
        "average_monthly_sales": 16 / 3,
        "peak_month": 1,
        "peak_month_count": 10,
        "lowest_month": 3,
        "lowest_month_count": 2,
    }


def test_parse_total_sales_uses_backend_field_name() -> None:
    assert parse_total_sales({"totalSales": 500}) == 500


def test_add_count_share_calculates_percentages_without_string_conversion() -> None:
    frame = add_count_share(yearly_sales_to_dataframe([
        {"year": 2023, "count": 25},
        {"year": 2024, "count": 75},
    ]))

    assert frame["share"].tolist() == [0.25, 0.75]
