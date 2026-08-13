from __future__ import annotations

from typing import Any

import pandas as pd

from utils.dataframe import normalize_numeric_columns, to_dataframe
from utils.validation import require_object


def yearly_sales_to_dataframe(data: list[dict[str, Any]]) -> pd.DataFrame:
    frame = to_dataframe(data, ["year", "count"])
    if frame.empty:
        return frame.astype({"year": "Int64", "count": "Int64"})
    frame = normalize_numeric_columns(frame, ["year", "count"], integer=True)
    return frame.sort_values("year").reset_index(drop=True)


def monthly_sales_to_dataframe(data: list[dict[str, Any]]) -> pd.DataFrame:
    frame = to_dataframe(data, ["month", "count"])
    if frame.empty:
        return frame.astype({"month": "Int64", "count": "Int64"})
    frame = normalize_numeric_columns(frame, ["month", "count"], integer=True)
    return frame.sort_values("month").reset_index(drop=True)


def summarize_yearly_sales(frame: pd.DataFrame) -> dict[str, Any]:
    if frame.empty:
        return {
            "total_sales": 0,
            "average_sales": 0.0,
            "year_count": 0,
            "best_year": None,
            "latest_year": None,
            "previous_year": None,
            "latest_year_count": None,
            "previous_year_count": None,
            "year_over_year_change": None,
            "year_over_year_pct": None,
        }
    best_idx = frame["count"].idxmax()
    latest_year = int(frame["year"].max())
    latest_count = int(frame.loc[frame["year"] == latest_year, "count"].iloc[0])
    previous = frame[frame["year"] < latest_year]
    previous_year = int(previous["year"].max()) if not previous.empty else None
    previous_count = int(previous.loc[previous["year"] == previous_year, "count"].iloc[0]) if previous_year else None
    change = latest_count - previous_count if previous_count is not None else None
    pct = (change / previous_count) if previous_count else None
    return {
        "total_sales": int(frame["count"].sum()),
        "average_sales": float(frame["count"].mean()),
        "year_count": int(frame["year"].nunique()),
        "best_year": int(frame.loc[best_idx, "year"]),
        "latest_year": latest_year,
        "previous_year": previous_year,
        "latest_year_count": latest_count,
        "previous_year_count": previous_count,
        "year_over_year_change": change,
        "year_over_year_pct": pct,
    }


def summarize_monthly_sales(frame: pd.DataFrame) -> dict[str, Any]:
    if frame.empty:
        return {
            "total_sales": 0,
            "average_monthly_sales": 0.0,
            "peak_month": None,
            "peak_month_count": None,
            "lowest_month": None,
            "lowest_month_count": None,
        }
    peak_idx = frame["count"].idxmax()
    low_idx = frame["count"].idxmin()
    return {
        "total_sales": int(frame["count"].sum()),
        "average_monthly_sales": float(frame["count"].mean()),
        "peak_month": int(frame.loc[peak_idx, "month"]),
        "peak_month_count": int(frame.loc[peak_idx, "count"]),
        "lowest_month": int(frame.loc[low_idx, "month"]),
        "lowest_month_count": int(frame.loc[low_idx, "count"]),
    }


def parse_total_sales(data: dict[str, Any]) -> int | None:
    payload = require_object(data, ["totalSales"])
    value = payload.get("totalSales")
    return None if value is None else int(value)


def add_count_share(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    if result.empty:
        result["share"] = pd.Series(dtype="float64")
        return result
    total = result["count"].sum()
    result["share"] = result["count"] / total if total else 0.0
    return result
