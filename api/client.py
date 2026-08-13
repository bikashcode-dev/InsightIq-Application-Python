from __future__ import annotations

from dataclasses import dataclass
import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)


class ApiClientError(Exception):
    """Base exception for controlled API failures shown by the UI."""


class BackendUnavailableError(ApiClientError):
    pass


class ApiHttpError(ApiClientError):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        super().__init__(message)


class InvalidJsonError(ApiClientError):
    pass


class InvalidApiResponseError(ApiClientError):
    pass


@dataclass(frozen=True)
class ApiResponse:
    success: bool
    message: str
    data: Any
    status_code: int
    timestamp: str | None = None

    @property
    def is_empty(self) -> bool:
        return self.success and (self.data == [] or self.data == {} or self.data is None)


def parse_api_response(payload: Any) -> ApiResponse:
    # Keep API parsing centralized so Spring Boot wrapper changes do not leak into page code.
    if not isinstance(payload, dict):
        logger.warning("Invalid ApiResponse structure: expected object, got %s", type(payload).__name__)
        raise InvalidApiResponseError("Backend response was not a JSON object.")

    required = {"success", "message", "data", "statusCode", "timestamp"}
    missing = required.difference(payload.keys())
    if missing:
        missing_list = ", ".join(sorted(missing))
        logger.warning("Invalid ApiResponse structure: missing %s", missing_list)
        raise InvalidApiResponseError(f"Backend ApiResponse missing field(s): {missing_list}.")

    if not isinstance(payload["success"], bool):
        raise InvalidApiResponseError("Backend ApiResponse field 'success' must be boolean.")
    if not isinstance(payload["message"], str):
        raise InvalidApiResponseError("Backend ApiResponse field 'message' must be string.")
    if not isinstance(payload["statusCode"], int):
        raise InvalidApiResponseError("Backend ApiResponse field 'statusCode' must be integer.")

    return ApiResponse(
        success=payload["success"],
        message=payload["message"],
        data=payload["data"],
        status_code=payload["statusCode"],
        timestamp=payload.get("timestamp"),
    )


class HttpClient:
    def __init__(self, base_url: str, timeout_seconds: float = 8.0):
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.headers = {"Accept": "application/json"}

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return self._request("GET", path, params=params)

    def post_text(self, path: str, body: str) -> str:
        return self._request(
            "POST",
            path,
            data=body,
            headers={"Content-Type": "text/plain", "Accept": "text/plain"},
            expect_json=False,
        )

    def get_api_response(self, path: str, params: dict[str, Any] | None = None) -> ApiResponse:
        response = parse_api_response(self.get(path, params=params))
        if not response.success:
            logger.warning("Backend ApiResponse failure for %s: %s", path, response.message)
            raise ApiHttpError(response.status_code, response.message)
        return response

    def get_api_data(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return self.get_api_response(path, params=params).data

    def get_text(self, path: str) -> str:
        return self._request("GET", path, expect_json=False)

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        data: Any = None,
        headers: dict[str, str] | None = None,
        expect_json: bool = True,
    ) -> Any:
        url = f"{self.base_url}/{path.lstrip('/')}"
        request_headers = self.headers if headers is None else headers
        logger.info("Requesting backend endpoint: %s %s", method, path)
        try:
            response = requests.request(
                method,
                url,
                params=params,
                data=data,
                headers=request_headers,
                timeout=self.timeout_seconds,
            )
            logger.info("Backend response status for %s %s: %s", method, path, response.status_code)
            response.raise_for_status()
        except requests.ConnectionError as exc:
            logger.warning("Backend connection failed for %s %s", method, path)
            raise BackendUnavailableError("InsightIQ backend is currently unavailable. Please start the Spring Boot service and try again.") from exc
        except requests.Timeout as exc:
            logger.warning("Backend request timed out for %s %s", method, path)
            raise BackendUnavailableError("InsightIQ backend request timed out. Please try again after the service is ready.") from exc
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else 0
            message = self._extract_error_message(exc.response)
            logger.warning("Backend HTTP error for %s %s: %s", method, path, status)
            raise ApiHttpError(status, message) from exc
        except requests.RequestException as exc:
            logger.exception("Unexpected backend communication error for %s %s", method, path)
            raise ApiClientError("Unexpected backend communication error.") from exc

        if not expect_json:
            return response.text

        try:
            return response.json()
        except ValueError as exc:
            logger.warning("Backend returned invalid JSON for %s %s", method, path)
            raise InvalidJsonError("Backend returned invalid JSON content.") from exc

    @staticmethod
    def _extract_error_message(response: requests.Response | None) -> str:
        if response is None:
            return "Backend returned an HTTP error."
        try:
            payload = response.json()
            if isinstance(payload, dict) and isinstance(payload.get("message"), str):
                return payload["message"]
        except ValueError:
            pass
        return response.text.strip() or f"Backend returned HTTP {response.status_code}."
