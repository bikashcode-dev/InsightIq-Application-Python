from __future__ import annotations

from typing import Any

from api.client import ApiResponse, HttpClient


class CarSalesApi:
    YEARLY_ENDPOINT = "/api/car-sales/yearly-count"

    def __init__(self, client: HttpClient):
        self.client = client

    def get_yearly_sales_response(self) -> ApiResponse:
        return self.client.get_api_response(self.YEARLY_ENDPOINT)

    def get_yearly_sales(self) -> list[dict[str, Any]]:
        return self.get_yearly_sales_response().data

    def get_state_sales(self) -> list[dict[str, Any]]:
        return self.client.get_api_data("/api/car-sales/state-count")

    def get_average_price(self) -> dict[str, Any]:
        return self.client.get_api_data("/api/car-sales/average-price")

    def get_brand_sales(self) -> list[dict[str, Any]]:
        return self.client.get_api_data("/api/car-sales/brand-count")

    def get_fuel_sales(self) -> list[dict[str, Any]]:
        return self.client.get_api_data("/api/car-sales/fuel-type-count")

    def get_payment_sales(self) -> list[dict[str, Any]]:
        return self.client.get_api_data("/api/car-sales/payment-mode-count")

    def get_model_sales(self) -> list[dict[str, Any]]:
        return self.client.get_api_data("/api/car-sales/model-count")

    def get_monthly_sales(self, year: int) -> list[dict[str, Any]]:
        return self.client.get_api_data("/api/car-sales/monthly-sales", params={"year": year})

    def get_city_sales(self) -> list[dict[str, Any]]:
        return self.client.get_api_data("/api/car-sales/city-count")

    def get_total_sales(self) -> dict[str, Any]:
        return self.client.get_api_data("/api/car-sales/total-sales")

    def check_health(self) -> str:
        return self.client.get_text("/Health/ok")
