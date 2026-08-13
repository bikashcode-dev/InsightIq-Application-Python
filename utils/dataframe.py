from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import pandas as pd

from utils.validation import DataValidationError, require_list_of_dicts


def to_dataframe(data: list[dict[str, Any]], required_fields: Iterable[str]) -> pd.DataFrame:
    fields = list(required_fields)
    rows = require_list_of_dicts(data, fields)
    return pd.DataFrame(rows, columns=fields)


def validate_required_columns(frame: pd.DataFrame, required_columns: Iterable[str]) -> None:
    missing = set(required_columns).difference(frame.columns)
    if missing:
        missing_list = ", ".join(sorted(missing))
        raise DataValidationError(f"DataFrame missing required column(s): {missing_list}.")


def normalize_numeric_columns(
    frame: pd.DataFrame,
    columns: Iterable[str],
    *,
    integer: bool = False,
    allow_null: bool = False,
) -> pd.DataFrame:
    normalized = frame.copy()
    for column in columns:
        validate_required_columns(normalized, [column])
        converted = pd.to_numeric(normalized[column], errors="coerce")
        invalid_mask = converted.isna() & normalized[column].notna()
        if invalid_mask.any():
            raise DataValidationError(f"Column '{column}' contains non-numeric value(s).")
        if converted.isna().any() and not allow_null:
            raise DataValidationError(f"Column '{column}' contains null value(s).")
        normalized[column] = converted.astype("Int64" if integer else "float64")
    return normalized


def normalize_date_columns(frame: pd.DataFrame, columns: Iterable[str], *, allow_null: bool = False) -> pd.DataFrame:
    normalized = frame.copy()
    for column in columns:
        validate_required_columns(normalized, [column])
        converted = pd.to_datetime(normalized[column], errors="coerce")
        invalid_mask = converted.isna() & normalized[column].notna()
        if invalid_mask.any():
            raise DataValidationError(f"Column '{column}' contains invalid date value(s).")
        if converted.isna().any() and not allow_null:
            raise DataValidationError(f"Column '{column}' contains null date value(s).")
        normalized[column] = converted
    return normalized
