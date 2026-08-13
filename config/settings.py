from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = PROJECT_ROOT / ".env"


@dataclass(frozen=True)
class Settings:
    spring_boot_base_url: str = "http://localhost:8080"
    api_timeout_seconds: float = 8.0
    ai_timeout_seconds: float = 60.0


def _read_timeout(raw_value: str | None, *, default: float = 8.0, name: str = "API_TIMEOUT_SECONDS") -> float:
    if raw_value is None or raw_value.strip() == "":
        return default
    try:
        timeout = float(raw_value)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number") from exc
    if timeout <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return timeout


def _read_base_url(raw_value: str | None, *, default: str = "http://localhost:8080") -> str:
    base_url = (raw_value or default).strip().rstrip("/")
    if not base_url:
        raise ValueError("SPRING_BOOT_BASE_URL cannot be empty")
    parsed = urlparse(base_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("SPRING_BOOT_BASE_URL must be a valid http(s) URL")
    if parsed.username or parsed.password:
        raise ValueError("SPRING_BOOT_BASE_URL must not include credentials")
    return base_url


def get_settings() -> Settings:
    load_dotenv(ENV_PATH)
    return Settings(
        spring_boot_base_url=_read_base_url(os.getenv("SPRING_BOOT_BASE_URL")),
        api_timeout_seconds=_read_timeout(os.getenv("API_TIMEOUT_SECONDS")),
        ai_timeout_seconds=_read_timeout(os.getenv("AI_TIMEOUT_SECONDS"), default=60.0, name="AI_TIMEOUT_SECONDS"),
    )
