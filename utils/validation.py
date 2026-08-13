from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any


class DataValidationError(ValueError):
    pass


def require_list_of_dicts(data: Any, required_fields: Iterable[str]) -> list[dict[str, Any]]:
    if not isinstance(data, list):
        raise DataValidationError("Expected backend data to be a list.")

    fields = set(required_fields)
    validated: list[dict[str, Any]] = []
    for index, item in enumerate(data):
        if not isinstance(item, Mapping):
            raise DataValidationError(f"Expected row {index + 1} to be an object.")
        missing = fields.difference(item.keys())
        if missing:
            missing_list = ", ".join(sorted(missing))
            raise DataValidationError(f"Row {index + 1} missing field(s): {missing_list}.")
        validated.append(dict(item))
    return validated


def require_object(data: Any, required_fields: Iterable[str]) -> dict[str, Any]:
    if not isinstance(data, Mapping):
        raise DataValidationError("Expected backend data to be an object.")
    missing = set(required_fields).difference(data.keys())
    if missing:
        missing_list = ", ".join(sorted(missing))
        raise DataValidationError(f"Backend data missing field(s): {missing_list}.")
    return dict(data)
