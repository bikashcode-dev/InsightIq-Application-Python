from __future__ import annotations

import pandas as pd
import pytest

from utils.dataframe import normalize_date_columns, normalize_numeric_columns, validate_required_columns
from utils.validation import DataValidationError


def test_validate_required_columns_rejects_missing_column() -> None:
    with pytest.raises(DataValidationError):
        validate_required_columns(pd.DataFrame({"year": [2024]}), ["year", "count"])


def test_normalize_numeric_columns_preserves_numeric_type() -> None:
    frame = normalize_numeric_columns(pd.DataFrame({"count": ["12"]}), ["count"], integer=True)

    assert frame["count"].tolist() == [12]
    assert str(frame["count"].dtype) == "Int64"


def test_normalize_date_columns_rejects_invalid_date() -> None:
    with pytest.raises(DataValidationError):
        normalize_date_columns(pd.DataFrame({"date": ["not-a-date"]}), ["date"])
