from __future__ import annotations


def format_count(value: int | float | None) -> str:
    if value is None:
        return "--"
    return f"{int(value):,}"


def format_currency_inr(value: int | float | None) -> str:
    if value is None:
        return "--"
    return f"Rs {value:,.0f}"
