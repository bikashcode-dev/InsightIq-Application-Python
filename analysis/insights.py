from __future__ import annotations

import pandas as pd


def top_count_finding(frame: pd.DataFrame, label_field: str) -> str | None:
    if frame.empty:
        return None
    top = frame.iloc[0]
    return f"Top {label_field}: {top[label_field]} with {int(top['count']):,} sales."
