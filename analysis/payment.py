from __future__ import annotations

import pandas as pd

from analysis.sales import add_count_share
from analysis.vehicle import count_rows_to_dataframe, ranking_summary
from utils.validation import DataValidationError


def payment_count_to_dataframe(data: list[dict], label_field: str = "paymentMode") -> pd.DataFrame:
    frame = count_rows_to_dataframe(data, label_field)
    if not frame.empty and (frame["count"] < 0).any():
        raise DataValidationError("Payment counts cannot be negative.")
    return add_count_share(frame)


def payment_summary(frame: pd.DataFrame, label_field: str = "paymentMode") -> dict:
    summary = ranking_summary(frame, label_field)
    if frame.empty:
        return {
            **summary,
            "least_label": None,
            "least_count": None,
            "top_share": None,
            "least_share": None,
            "top_two_share": None,
        }
    least = frame.sort_values("count", ascending=True).iloc[0]
    top_share = _share(summary["top_count"], summary["total_count"])
    least_share = _share(int(least["count"]), summary["total_count"])
    top_two_share = _share(int(frame.head(2)["count"].sum()), summary["total_count"])
    return {
        **summary,
        "least_label": least[label_field],
        "least_count": int(least["count"]),
        "top_share": top_share,
        "least_share": least_share,
        "top_two_share": top_two_share,
    }


def build_payment_insights(frame: pd.DataFrame, label_field: str = "paymentMode") -> list[str]:
    summary = payment_summary(frame, label_field)
    if not frame.empty and summary["total_count"] == 0:
        return ["Payment modes are present, but total recorded payment count is zero."]
    if frame.empty:
        return []
    insights = [
        f"Dominant payment mode: {summary['top_label']} with {summary['top_count']:,} sales ({summary['top_share']:.1%} share).",
        f"Least-used payment mode: {summary['least_label']} with {summary['least_count']:,} sales ({summary['least_share']:.1%} share).",
        f"Payment mix includes {summary['item_count']:,} modes across {summary['total_count']:,} recorded sales.",
    ]
    if summary["top_two_share"] is not None:
        insights.append(f"Top 2 payment modes represent {summary['top_two_share']:.1%} of recorded payment-mode sales.")
    return insights


def _share(count: int | None, total: int | None) -> float:
    return count / total if count is not None and total else 0.0
