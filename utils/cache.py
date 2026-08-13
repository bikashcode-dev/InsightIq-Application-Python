from __future__ import annotations

import streamlit as st

from ai.analyst import AnalystService
from ai.client import AIClient
from api.car_sales_api import CarSalesApi
from api.client import ApiResponse, HttpClient
from config.settings import Settings


@st.cache_resource(show_spinner=False)
def get_http_client(base_url: str, timeout_seconds: float) -> HttpClient:
    return HttpClient(base_url=base_url, timeout_seconds=timeout_seconds)


@st.cache_resource(show_spinner=False)
def get_car_sales_api(base_url: str, timeout_seconds: float) -> CarSalesApi:
    return CarSalesApi(get_http_client(base_url, timeout_seconds))


@st.cache_resource(show_spinner=False)
def get_ai_client(base_url: str, timeout_seconds: float) -> AIClient:
    return AIClient(get_http_client(base_url, timeout_seconds))


@st.cache_resource(show_spinner=False)
def get_analyst_service(base_url: str, timeout_seconds: float) -> AnalystService:
    return AnalystService(get_ai_client(base_url, timeout_seconds))


@st.cache_data(ttl=60, show_spinner=False)
def load_yearly_sales_response(base_url: str, timeout_seconds: float) -> ApiResponse:
    return get_car_sales_api(base_url, timeout_seconds).get_yearly_sales_response()


@st.cache_data(ttl=60, show_spinner=False)
def load_monthly_sales(base_url: str, timeout_seconds: float, year: int) -> list[dict]:
    return get_car_sales_api(base_url, timeout_seconds).get_monthly_sales(year)


@st.cache_data(ttl=60, show_spinner=False)
def load_total_sales(base_url: str, timeout_seconds: float) -> dict:
    return get_car_sales_api(base_url, timeout_seconds).get_total_sales()


@st.cache_data(ttl=60, show_spinner=False)
def load_average_price(base_url: str, timeout_seconds: float) -> dict:
    return get_car_sales_api(base_url, timeout_seconds).get_average_price()


@st.cache_data(ttl=60, show_spinner=False)
def load_brand_sales(base_url: str, timeout_seconds: float) -> list[dict]:
    return get_car_sales_api(base_url, timeout_seconds).get_brand_sales()


@st.cache_data(ttl=60, show_spinner=False)
def load_model_sales(base_url: str, timeout_seconds: float) -> list[dict]:
    return get_car_sales_api(base_url, timeout_seconds).get_model_sales()


@st.cache_data(ttl=60, show_spinner=False)
def load_state_sales(base_url: str, timeout_seconds: float) -> list[dict]:
    return get_car_sales_api(base_url, timeout_seconds).get_state_sales()


@st.cache_data(ttl=60, show_spinner=False)
def load_city_sales(base_url: str, timeout_seconds: float) -> list[dict]:
    return get_car_sales_api(base_url, timeout_seconds).get_city_sales()


@st.cache_data(ttl=60, show_spinner=False)
def load_fuel_sales(base_url: str, timeout_seconds: float) -> list[dict]:
    return get_car_sales_api(base_url, timeout_seconds).get_fuel_sales()


@st.cache_data(ttl=60, show_spinner=False)
def load_payment_sales(base_url: str, timeout_seconds: float) -> list[dict]:
    return get_car_sales_api(base_url, timeout_seconds).get_payment_sales()


def clear_backend_cache() -> None:
    st.cache_data.clear()


def car_sales_api_from_settings(settings: Settings) -> CarSalesApi:
    return get_car_sales_api(settings.spring_boot_base_url, settings.api_timeout_seconds)

