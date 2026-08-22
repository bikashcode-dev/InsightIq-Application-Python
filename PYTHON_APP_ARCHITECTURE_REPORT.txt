<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f3460,50:1a1a2e,100:F63366&height=200&section=header&text=InsightIQ%20Python%20—%20Architecture&fontSize=42&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Architecture%20%26%20Status%20Report%20%C2%B7%20Streamlit%20Analytics%20App&descAlignY=58&descSize=16" width="100%"/>

![Status](https://img.shields.io/badge/Backend-Frozen-e94560?style=for-the-badge)
![Scope](https://img.shields.io/badge/Scope-Python%20App%20Only-4EA8DE?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-21%20passed-6DB33F?style=for-the-badge)
![DB Access](https://img.shields.io/badge/Direct%20SQL-None-FFD43B?style=for-the-badge)

</div>

> **Scope:** This report covers only the Python Streamlit analytics app (`insightiq-python`). The Spring Boot backend is **frozen** — this document does not describe or authorize any backend change.

---

## 📌 Table of Contents

- [Backend Freeze Rule](#-backend-freeze-rule)
- [Final Architecture](#-final-architecture)
- [Layered Module Map](#-layered-module-map)
- [Existing REST APIs Used](#-existing-rest-apis-used)
- [Runtime Validation Summary](#-runtime-validation-summary)
- [Layer-by-Layer Reference](#-layer-by-layer-reference)
- [Testing Coverage](#-testing-coverage)
- [Functionality Status](#-functionality-status)
- [Architecture Decisions](#-architecture-decisions)
- [Recommended Next Phase](#-recommended-next-phase)

---

## 🔒 Backend Freeze Rule

<table>
<tr>
<td width="50%" valign="top">

### ✅ Allowed
- Call existing REST APIs from Python
- Read existing API contracts for integration
- Refresh / read backend data at runtime

</td>
<td width="50%" valign="top">

### 🚫 Not Allowed
- Edit controllers, services, repositories, entities, DTOs
- Edit backend config or backend tests
- Create new backend APIs
- Modify MySQL / database data

</td>
</tr>
</table>

> If a Python feature needs a backend capability that doesn't exist yet, it is marked **TODO / unavailable** in Python — the app continues using only supported APIs.

---

## 🏗 Final Architecture

```mermaid
flowchart LR
    BE["☕ Spring Boot REST API<br/>(frozen)"] -->|JSON / ApiResponse| CLIENT["🌐 Python API Client<br/>api/client.py"]
    CLIENT --> DF["🐼 Pandas DataFrame /<br/>Python structures"]
    DF --> AN["🧮 Analysis Modules<br/>analysis/*"]
    AN --> VIZ["📊 Plotly Figures<br/>visualization/*"]
    VIZ --> PAGES["🖥️ Streamlit Pages<br/>pages/*"]

    style BE fill:#16213e,stroke:#6DB33F,color:#fff
    style CLIENT fill:#0f3460,stroke:#4EA8DE,color:#fff
    style DF fill:#1a1a2e,stroke:#FFD43B,color:#fff
    style AN fill:#1a1a2e,stroke:#FFD43B,color:#fff
    style VIZ fill:#0f3460,stroke:#F63366,color:#fff
    style PAGES fill:#16213e,stroke:#F63366,color:#fff
```

> ⚠️ **Python never connects directly to MySQL and never executes SQL.** Every data path goes through the Spring Boot REST layer.

---

## 🗺 Layered Module Map

```mermaid
flowchart TD
    subgraph Pages["📄 Page Layer — pages/"]
        P1[overview.py]
        P2[sales_analytics.py]
        P3[vehicle_analytics.py]
        P4[location_analytics.py]
        P5[payment_analytics.py]
        P6[customer_insights.py]
        P7[ai_analyst.py]
        P8[reports.py]
        P9[data_explorer.py]
        P10[settings.py]
    end

    subgraph Components["🧩 Component Layer — components/"]
        C1[metrics.py]
        C2[charts.py]
        C3[tables.py]
        C4[states.py]
        C5[filters.py]
        C6[chat.py]
    end

    subgraph Viz["📊 Visualization Layer — visualization/"]
        V1[common.py]
        V2[sales.py]
        V3[vehicle.py]
        V4[payment.py]
        V5["location.py 🚧"]
    end

    subgraph Analysis["🧮 Analysis Layer — analysis/"]
        A1[sales.py]
        A2[vehicle.py]
        A3[payment.py]
        A4[insights.py]
        A5["location.py 🚧"]
    end

    subgraph Cache["♻️ Cache Layer — utils/cache.py"]
        CA1[get_http_client]
        CA2[get_car_sales_api]
        CA3["load_* functions<br/>st.cache_data ttl=60"]
    end

    subgraph API["🌐 API Layer — api/"]
        AP1[client.py<br/>HttpClient]
        AP2[car_sales_api.py<br/>CarSalesApi]
    end

    subgraph Util["🛠 Utility Layer — utils/"]
        U1[dataframe.py]
        U2[formatting.py]
        U3[validation.py]
    end

    subgraph AI["🤖 AI Layer — ai/"]
        AI1[client.py<br/>AIClient]
        AI2[analyst.py<br/>AnalystService]
    end

    Pages --> Components
    Pages --> Analysis
    Pages --> AI
    Analysis --> Viz
    Analysis --> Util
    Pages --> Cache
    Cache --> API
    AI --> API
    API -->|REST| Backend["☕ Spring Boot<br/>(frozen)"]

    style Backend fill:#16213e,stroke:#6DB33F,color:#fff
    style API fill:#0f3460,stroke:#4EA8DE,color:#fff
    style AI fill:#0f3460,stroke:#F63366,color:#fff
```

---

## 🌐 Existing REST APIs Used

| Category | Endpoint | Notes |
|---|---|---|
| Health | `GET /Health/ok` | Backend connectivity check |
| Car Sales | `GET /api/car-sales/yearly-count` | Yearly aggregate |
| Car Sales | `GET /api/car-sales/monthly-sales?year={year}` | Monthly aggregate |
| Car Sales | `GET /api/car-sales/state-count` | Sales by state |
| Car Sales | `GET /api/car-sales/city-count` | Sales by city |
| Car Sales | `GET /api/car-sales/brand-count` | Sales by brand |
| Car Sales | `GET /api/car-sales/model-count` | Sales by model |
| Car Sales | `GET /api/car-sales/fuel-type-count` | Sales by fuel type |
| Car Sales | `GET /api/car-sales/payment-mode-count` | Sales by payment mode |
| Car Sales | `GET /api/car-sales/average-price` | Average price KPI |
| Car Sales | `GET /api/car-sales/total-sales` | Total sales KPI |
| AI | `POST /api/ai/ask` | Natural-language question → text answer |

> All calls go through the centralized API layer (`api/`) — **never directly from page code**.

---

## ✅ Runtime Validation Summary

| Check | Result |
|---|---|
| `python -m pytest` | **21 passed**, 1 warning |
| Spring Boot health endpoint (`/Health/ok`) | ✅ OK |
| Streamlit startup check | ✅ HTTP 200 |
| Sales Analytics page runtime check | ✅ Passed |
| Year selector runtime check | ✅ Passed |
| Real API → DataFrame flow | ✅ Passed |
| Plotly figure creation | ✅ Passed |
| Direct SQL / MySQL scan in Python code | ✅ Clean (none found) |
| Database modified during validation | ❌ No |
| Spring Boot modified during validation | ❌ No |

<details>
<summary>⚠️ Known environment warnings (tooling noise, not app crashes)</summary>

- Pytest cache warning caused by `.pytest_cache` access/path issue
- Streamlit test runner may print a `ScriptRunContext` warning in bare test mode
- Python temp cleanup may print a `PermissionError` after successful checks

</details>

---

## 📚 Layer-by-Layer Reference

<details>
<summary><b>🖥️ Main Application Entry — <code>app.py</code></b></summary>

**Purpose:** Configures the Streamlit page, loads settings, defines sidebar navigation, routes page names to render functions.

**Functions:** `main()`

**Pages routed:** Backend Connection · Sales Analytics · Vehicle Analytics · Location Analytics · Payment Analytics · Customer Insights · AI Analyst · Reports & Insights · Data Explorer · Settings

</details>

<details>
<summary><b>⚙️ Configuration Layer — <code>config/settings.py</code></b></summary>

**Purpose:** Loads environment configuration, keeps backend URL/timeout configurable, prevents hardcoded URLs in page code.

**Classes:** `Settings`
**Functions:** `_read_timeout(raw_value)` · `get_settings()`

**Environment variables:**
| Variable | Default |
|---|---|
| `SPRING_BOOT_BASE_URL` | `http://localhost:8080` |
| `API_TIMEOUT_SECONDS` | `8` |

</details>

<details>
<summary><b>🌐 API Layer — <code>api/client.py</code> & <code>api/car_sales_api.py</code></b></summary>

**Rule:** Pages never call `requests` directly — all Spring Boot communication lives in `api/` and `utils/cache.py`.

**`api/client.py`** — Central HTTP communication, error handling, JSON parsing, `ApiResponse` wrapper validation, plain-text endpoint support.

Classes: `ApiClientError` · `BackendUnavailableError` · `ApiHttpError` · `InvalidJsonError` · `InvalidApiResponseError` · `ApiResponse` · `HttpClient`
Function: `parse_api_response(payload)`

`HttpClient` methods: `__init__` · `get` · `post_text` · `get_api_response` · `get_api_data` · `get_text` · `_request` · `_extract_error_message`

**`api/car_sales_api.py`** — Domain-specific wrapper around car-sales endpoints; keeps endpoint paths out of page code.

Class: `CarSalesApi` — `get_yearly_sales_response` · `get_yearly_sales` · `get_state_sales` · `get_average_price` · `get_brand_sales` · `get_fuel_sales` · `get_payment_sales` · `get_model_sales` · `get_monthly_sales(year)` · `get_city_sales` · `get_total_sales` · `check_health`

</details>

<details>
<summary><b>🧮 Analysis Layer — <code>analysis/</code></b></summary>

Converts API data into clean DataFrames, validates payload fields, computes deterministic totals/rankings/shares/KPIs. Keeps business math out of pages.

| File | Functions | Used For |
|---|---|---|
| `sales.py` | `yearly_sales_to_dataframe` · `monthly_sales_to_dataframe` · `summarize_yearly_sales` · `summarize_monthly_sales` · `parse_total_sales` · `add_count_share` | Sales Analytics page, trends, KPIs, year comparison |
| `vehicle.py` | `count_rows_to_dataframe` · `ranking_summary` · `parse_average_price` | Brand/model/fuel transforms, rankings, avg-price KPI |
| `payment.py` | `payment_count_to_dataframe` | Payment mode counts + share |
| `insights.py` | `top_count_finding` | Deterministic insight text from rankings |
| `location.py` | — | 🚧 Placeholder for future location analysis |

</details>

<details>
<summary><b>📊 Visualization Layer — <code>visualization/</code></b></summary>

Owns all Plotly figure creation; keeps chart styling reusable and out of page modules.

| File | Functions |
|---|---|
| `common.py` | `apply_standard_layout(fig, title)` + shared style constants (`PRIMARY_COLOR`, `ACCENT_COLOR`, `SECONDARY_COLOR`, `COLOR_SEQUENCE`) |
| `sales.py` | `yearly_sales_bar` · `monthly_sales_line` · `count_comparison_bar` |
| `vehicle.py` | `horizontal_count_bar` |
| `payment.py` | `payment_share_donut` · `distribution_donut` |
| `location.py` | 🚧 Placeholder for future location charts |

</details>

<details>
<summary><b>🧩 Component Layer — <code>components/</code></b></summary>

Reusable Streamlit UI building blocks — prevents duplicated UI code across pages.

| File | Functions |
|---|---|
| `metrics.py` | `metric_row(items)` |
| `charts.py` | `render_chart(fig)` |
| `tables.py` | `render_dataframe(frame)` |
| `states.py` | `render_backend_error` · `render_empty_state` · `render_planned_state` · `handle_api_error` |
| `filters.py` | `year_selector(years, default_year=None)` |
| `chat.py` | `render_ai_foundation_note` |

</details>

<details>
<summary><b>♻️ Cache Layer — <code>utils/cache.py</code></b></summary>

Central Streamlit caching for API clients and read-only backend data; avoids repeated REST calls on every rerun; provides explicit cache clearing for refresh buttons.

**Functions:** `get_http_client` · `get_car_sales_api` · `load_yearly_sales_response` · `load_monthly_sales` · `load_total_sales` · `load_average_price` · `clear_backend_cache` · `car_sales_api_from_settings`

**Cache behavior:**
- API client objects → `st.cache_resource`
- API data → `st.cache_data(ttl=60)`
- Refresh buttons → `clear_backend_cache()`

</details>

<details>
<summary><b>🛠 Utility Layer — <code>utils/</code></b></summary>

| File | Functions |
|---|---|
| `dataframe.py` | `to_dataframe` · `validate_required_columns` · `normalize_numeric_columns` · `normalize_date_columns` |
| `formatting.py` | `format_count` · `format_currency_inr` |
| `validation.py` | `DataValidationError` (class) · `require_list_of_dicts` · `require_object` |

</details>

<details>
<summary><b>🤖 AI Layer — <code>ai/</code></b></summary>

**Rule:** AI is optional and not required for normal analytics pages. It calls the existing `/api/ai/ask` endpoint only — **never** Ollama directly, **never** SQL.

| File | Class | Methods |
|---|---|---|
| `client.py` | `AIClient` | `__init__(http_client)` · `ask(question)` |
| `analyst.py` | `AnalystService` | `__init__(ai_client)` · `ask_backend_ai(question)` |

</details>

<details>
<summary><b>📄 Page Layer — <code>pages/</code></b></summary>

Pages orchestrate the user workflow: load only the data needed, call analysis functions, call visualization functions, render UI. **No direct SQL or `requests` calls in pages.**

| Page | Functions | Current Role |
|---|---|---|
| `overview.py` | `render(settings)` | Backend connection/status screen — verifies real backend + yearly API response |
| `sales_analytics.py` | `render(settings)` · `_month_metric` · `_comparison_frame` | ✅ Real page — KPIs, yearly chart, monthly chart, comparison chart, data preview |
| `vehicle_analytics.py` | `render()` | 🚧 Shell / planned — target: brand/model/fuel/avg-price APIs |
| `location_analytics.py` | `render()` | 🚧 Shell / planned — target: state/city count APIs |
| `payment_analytics.py` | `render()` | 🚧 Shell / planned — target: payment-mode count API |
| `customer_insights.py` | `render()` | 🚧 Planned/unavailable — no privacy-safe customer aggregate API yet |
| `ai_analyst.py` | `render()` | 🚧 Optional AI Q&A page — calls `/api/ai/ask` only after user action |
| `reports.py` | `render()` | 🚧 Future reports page — must use real existing API data only |
| `data_explorer.py` | `render()` | 🚧 Planned/unavailable — no record-level REST API yet |
| `settings.py` | `render(settings)` | ✅ Shows app/backend configuration |

</details>

---

## 🧪 Testing Coverage

```mermaid
pie showData
    title 21 Passing Tests by File
    "test_api_client.py (7)" : 7
    "test_sales_analysis.py (8)" : 8
    "test_dataframe.py (3)" : 3
    "test_settings.py (3)" : 3
```

<details>
<summary><b>Full test list</b></summary>

**`tests/test_api_client.py`**
- `test_parse_api_response_extracts_verified_fields`
- `test_parse_api_response_detects_empty_successful_dataset`
- `test_parse_api_response_rejects_missing_fields`
- `test_parse_api_response_rejects_non_object`
- `test_failed_response_can_be_raised_by_client_logic`
- `test_car_sales_api_methods_use_verified_backend_contracts`
- `test_http_client_raises_api_error_for_failed_api_response`

**`tests/test_dataframe.py`**
- `test_validate_required_columns_rejects_missing_column`
- `test_normalize_numeric_columns_preserves_numeric_type`
- `test_normalize_date_columns_rejects_invalid_date`

**`tests/test_sales_analysis.py`**
- `test_yearly_sales_to_dataframe_sorts_and_types`
- `test_yearly_sales_empty_dataset_has_expected_columns`
- `test_yearly_sales_summary`
- `test_yearly_sales_rejects_missing_fields`
- `test_yearly_sales_rejects_invalid_numeric_values`
- `test_monthly_sales_summary_identifies_peak_and_lowest_months`
- `test_parse_total_sales_uses_backend_field_name`
- `test_add_count_share_calculates_percentages_without_string_conversion`

**`tests/test_settings.py`**
- `test_default_timeout_when_missing`
- `test_timeout_must_be_positive`
- `test_timeout_accepts_number`

</details>

---

## 📊 Functionality Status

| ✅ Working | 🚧 Partially Built / Planned | ⛔ Unavailable (no backend API yet) |
|---|---|---|
| Environment-based backend URL & timeout | Vehicle Analytics page | Record-level data explorer |
| Central API client | Location Analytics page | Price distribution by brand/model/state |
| `ApiResponse` validation | Payment Analytics page | Mileage distribution |
| Backend health check | AI Analyst full product UI | Engine vs price analytics |
| Yearly / monthly / total sales REST loading | Reports & Insights page | Revenue by brand/state/month/year |
| Average price REST loading | Data Explorer | Customer segmentation |
| Pandas conversion & validation | Customer Insights | Warranty analysis |
| Sales Analytics KPIs & charts | | Advanced multi-filter dashboard |
| Year selector | | |
| Controlled backend error state | | |
| Unit tests (21 passing) | | |

---

## 🧭 Architecture Decisions

1. Python is a **dashboard/analytics layer**, not a backend replacement
2. Spring Boot remains the **only** database access layer
3. Python calls **REST APIs only**
4. Pages **do not** call `requests` directly
5. API parsing is **centralized**
6. DataFrame validation is **explicit**
7. AI / Ollama is **optional**
8. **No fake/mock runtime data** used for validation
9. Missing backend capability → marked **unavailable/TODO**, never faked
10. Backend code is **frozen** — must not change during Python development

---

## 🗓 Recommended Next Phase

```mermaid
flowchart TD
    S0["0️⃣ Reconcile & approve current<br/>Sales Analytics implementation"] --> S1
    S1["1️⃣ Build Vehicle Analytics<br/>(brand/model/fuel/avg-price APIs only)"] --> S2
    S2["2️⃣ Build Location Analytics<br/>(state/city APIs only)"] --> S3
    S3["3️⃣ Build Payment Analytics<br/>(payment-mode API only)"] --> S4
    S4["4️⃣ Keep Customer Insights & Data Explorer<br/>unavailable/TODO until matching APIs exist"] --> S5
    S5["5️⃣ Add AI Analyst as optional workflow<br/>(/api/ai/ask only)"] --> V

    V{"✅ Validate after each phase"}
    V --> V1["python -m pytest"]
    V --> V2["Streamlit startup check"]
    V --> V3["Real API runtime check"]
    V --> V4["No SQL/MySQL scan"]
    V --> V5["Confirm no Spring Boot changes"]

    style S0 fill:#1a1a2e,stroke:#F63366,color:#fff
    style V fill:#0f3460,stroke:#FFD43B,color:#fff
```

---

<div align="center">

*Report generated 2026-08-12. Backend API access is allowed only for reference/runtime data — Python app development must never modify backend code or database state.*

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:F63366,100:0f3460&height=100&section=footer" width="100%"/>

</div>
