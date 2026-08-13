# InsightIQ Python Analytics

InsightIQ Python Analytics is the Streamlit analytics companion for the existing InsightIQ Spring Boot backend. Phase 2 focuses on the Python-side API and data foundation: centralized REST communication, verified Spring Boot `ApiResponse` parsing, data validation, Pandas normalization, caching, logging, and a small backend connection verification screen.

The Python app never connects directly to MySQL and never executes SQL. All database access remains behind the existing Spring Boot backend.

## Technology Stack

- Python 3
- Streamlit
- Pandas
- Plotly
- Requests
- python-dotenv

## Phase 2 Scope

Included now:

- environment-based backend configuration
- centralized HTTP client
- HTTP, connection, timeout, invalid JSON, invalid response, and backend error handling
- Spring Boot `ApiResponse` parser with success and empty-result distinction
- car sales API service for verified backend endpoints
- AI client foundation for the verified Spring Boot `/api/ai/ask` endpoint
- reusable JSON to DataFrame normalization helpers
- numeric and date normalization with explicit validation errors
- cached read-only yearly sales API call with refresh button
- development backend connection screen
- lightweight API logging without customer/private data
- unit tests for config, API parsing, validation, and DataFrame conversion

Not included yet:

- full dashboard
- final premium visual design
- all analytics pages
- AI Analyst product UI
- fake data fallback
- direct MySQL access
- Spring Boot backend changes

## Environment Configuration

Create `.env` from the safe example file:

```powershell
Copy-Item .env.example .env
```

Default values:

```env
SPRING_BOOT_BASE_URL=http://localhost:8080
API_TIMEOUT_SECONDS=8
```

Do not commit `.env`.

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Start Spring Boot

Start the existing InsightIQ Spring Boot backend separately. The expected backend URL for local development is:

```text
http://localhost:8080
```

The Python app currently verifies this real endpoint:

```http
GET /api/car-sales/yearly-count
```

Expected successful backend wrapper:

```json
{
  "success": true,
  "message": "Data Read Successfully",
  "data": [
    {"year": 2023, "count": 1200}
  ],
  "statusCode": 200,
  "timestamp": "..."
}
```

The AI foundation targets the existing plain-text Spring Boot endpoint:

```http
POST /api/ai/ask
```

Python does not call Ollama directly.

## Run Streamlit

```powershell
python -m streamlit run app.py
```

Open the URL shown by Streamlit. The `Backend Connection` screen displays:

- connection status
- verified endpoint
- record count
- `ApiResponse` metadata
- a small Pandas preview of yearly sales data

If Spring Boot is not running, the app shows a controlled disconnected state instead of a Python traceback.

## Tests

```powershell
python -m pytest -q
```

The unit tests do not require a running backend.

## Troubleshooting

Backend unavailable:

- confirm the Spring Boot app is running
- confirm it is listening on `http://localhost:8080`
- update `SPRING_BOOT_BASE_URL` in `.env` if the backend uses another port
- click `Refresh backend data` in the Streamlit screen after starting the backend

Invalid response structure:

- confirm the backend endpoint still returns the verified `ApiResponse` fields: `success`, `message`, `data`, `statusCode`, `timestamp`
- check whether a backend exception returned a different payload

Empty data:

- the request succeeded, but the backend returned an empty `data` list
- this is different from a failed API call

Monthly analytics note:

- backend monthly sales depends on `date_of_purchase`
- current CSV ingestion does not populate `timeOfPurchaseDate`, so monthly analytics may be empty until that backend issue is fixed later
