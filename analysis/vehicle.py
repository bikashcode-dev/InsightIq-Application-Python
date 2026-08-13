from __future__ import annotations

from typing import Any

import pandas as pd

from utils.dataframe import normalize_numeric_columns, to_dataframe
from utils.validation import require_object


def count_rows_to_dataframe(data: list[dict[str, Any]], label_field: str) -> pd.DataFrame:
    frame = to_dataframe(data, [label_field, "count"])
    if frame.empty:
        return frame.astype({label_field: "object", "count": "Int64"})
    frame = normalize_numeric_columns(frame, ["count"], integer=True)
    return frame.sort_values("count", ascending=False).reset_index(drop=True)


def ranking_summary(frame: pd.DataFrame, label_field: str) -> dict[str, Any]:
    if frame.empty:
        return {"top_label": None, "top_count": None, "item_count": 0, "total_count": 0}
    top = frame.iloc[0]
    return {
        "top_label": top[label_field],
        "top_count": int(top["count"]),
        "item_count": int(len(frame)),
        "total_count": int(frame["count"].sum()),
    }


def top_n_rows(frame: pd.DataFrame, limit: int = 10) -> pd.DataFrame:
    if frame.empty:
        return frame.copy()
    return frame.head(limit).reset_index(drop=True)


def build_vehicle_insights(
    brand_frame: pd.DataFrame,
    model_frame: pd.DataFrame,
    fuel_frame: pd.DataFrame,
) -> list[str]:
    insights: list[str] = []
    for frame, field, label in (
        (brand_frame, "brand", "Leading brand"),
        (model_frame, "model", "Leading model"),
        (fuel_frame, "fuelType", "Dominant fuel type"),
    ):
        summary = ranking_summary(frame, field)
        if summary["top_label"] is not None and summary["top_count"] is not None:
            share = _share(summary["top_count"], summary["total_count"])
            insights.append(f"{label}: {summary['top_label']} with {summary['top_count']:,} sales ({share:.1%} share).")
    if not brand_frame.empty and not model_frame.empty:
        insights.append(f"Vehicle mix covers {len(brand_frame):,} brands and {len(model_frame):,} models.")
    return insights


def parse_average_price(data: dict[str, Any]) -> float | None:
    payload = require_object(data, ["averagePrice"])
    value = payload.get("averagePrice")
    return None if value is None else float(value)


def _share(count: int, total: int) -> float:
    return count / total if total else 0.0
