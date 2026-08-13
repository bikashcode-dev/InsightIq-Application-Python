from __future__ import annotations

import pytest

from api.car_sales_api import CarSalesApi
from api.client import ApiHttpError, HttpClient, InvalidApiResponseError, parse_api_response


def test_parse_api_response_extracts_verified_fields() -> None:
    parsed = parse_api_response(
        {
            "success": True,
            "message": "Data Read Successfully",
            "data": [{"year": 2024, "count": 10}],
            "statusCode": 200,
            "timestamp": "2026-08-12T10:00:00",
        }
    )

    assert parsed.success is True
    assert parsed.data == [{"year": 2024, "count": 10}]
    assert parsed.status_code == 200
    assert parsed.is_empty is False


def test_parse_api_response_detects_empty_successful_dataset() -> None:
    parsed = parse_api_response(
        {
            "success": True,
            "message": "Data Read Successfully",
            "data": [],
            "statusCode": 200,
            "timestamp": "2026-08-12T10:00:00",
        }
    )

    assert parsed.success is True
    assert parsed.is_empty is True


def test_parse_api_response_rejects_missing_fields() -> None:
    with pytest.raises(InvalidApiResponseError):
        parse_api_response({"success": True, "data": []})


def test_parse_api_response_rejects_non_object() -> None:
    with pytest.raises(InvalidApiResponseError):
        parse_api_response([])


def test_failed_response_can_be_raised_by_client_logic() -> None:
    parsed = parse_api_response(
        {
            "success": False,
            "message": "Backend failed",
            "data": {"totalRecords": 0, "successCount": 0, "failedCount": 0},
            "statusCode": 500,
            "timestamp": "2026-08-12T10:00:00",
        }
    )

    with pytest.raises(ApiHttpError):
        if not parsed.success:
            raise ApiHttpError(parsed.status_code, parsed.message)


def test_car_sales_api_methods_use_verified_backend_contracts() -> None:
    calls: list[tuple[str, dict | None]] = []

    class FakeClient:
        def get_api_response(self, path: str, params: dict | None = None):
            calls.append((path, params))
            return parse_api_response(
                {
                    "success": True,
                    "message": "Data Read Successfully",
                    "data": [{"year": 2024, "count": 3}],
                    "statusCode": 200,
                    "timestamp": "2026-08-12T10:00:00",
                }
            )

        def get_api_data(self, path: str, params: dict | None = None):
            calls.append((path, params))
            return []

        def get_text(self, path: str):
            calls.append((path, None))
            return "ok"

    api = CarSalesApi(FakeClient())  # type: ignore[arg-type]

    assert api.get_yearly_sales_response().data == [{"year": 2024, "count": 3}]
    api.get_yearly_sales()
    api.get_state_sales()
    api.get_average_price()
    api.get_brand_sales()
    api.get_fuel_sales()
    api.get_payment_sales()
    api.get_model_sales()
    api.get_monthly_sales(2024)
    api.get_city_sales()
    api.get_total_sales()
    api.check_health()

    assert calls == [
        ("/api/car-sales/yearly-count", None),
        ("/api/car-sales/yearly-count", None),
        ("/api/car-sales/state-count", None),
        ("/api/car-sales/average-price", None),
        ("/api/car-sales/brand-count", None),
        ("/api/car-sales/fuel-type-count", None),
        ("/api/car-sales/payment-mode-count", None),
        ("/api/car-sales/model-count", None),
        ("/api/car-sales/monthly-sales", {"year": 2024}),
        ("/api/car-sales/city-count", None),
        ("/api/car-sales/total-sales", None),
        ("/Health/ok", None),
    ]


def test_http_client_raises_api_error_for_failed_api_response(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_request(*args, **kwargs):
        class Response:
            status_code = 200

            def raise_for_status(self) -> None:
                return None

            def json(self):
                return {
                    "success": False,
                    "message": "Nope",
                    "data": {},
                    "statusCode": 500,
                    "timestamp": "2026-08-12T10:00:00",
                }

        return Response()

    monkeypatch.setattr("api.client.requests.request", fake_request)

    with pytest.raises(ApiHttpError, match="Nope"):
        HttpClient("http://backend").get_api_data("/api/car-sales/yearly-count")
