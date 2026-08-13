from __future__ import annotations

import pytest

from config.settings import _read_base_url, _read_timeout


def test_default_timeout_when_missing() -> None:
    assert _read_timeout(None) == 8.0


def test_timeout_must_be_positive() -> None:
    with pytest.raises(ValueError):
        _read_timeout("0")


def test_timeout_accepts_number() -> None:
    assert _read_timeout("2.5") == 2.5


def test_base_url_accepts_http_url_without_trailing_slash() -> None:
    assert _read_base_url("http://localhost:8080/") == "http://localhost:8080"


@pytest.mark.parametrize("value", ["localhost:8080", "ftp://localhost:8080", "http://user:pass@localhost:8080"])
def test_base_url_rejects_unsafe_or_invalid_values(value: str) -> None:
    with pytest.raises(ValueError):
        _read_base_url(value)
