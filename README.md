# InsightIQ — Sales Analytics Platform

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](#license) [![Python](https://img.shields.io/badge/python-3.9%2B-blue)](#how-to-run-it) ![Streamlit](https://img.shields.io/badge/streamlit-yes-brightgreen)

InsightIQ is a Streamlit-based analytics frontend that connects to an existing Spring Boot REST backend to transform vehicle sales data into interactive dashboards, charts, reports, and a natural-language "AI Analyst" experience for business users.

Key goals:
- Turn backend sales data into actionable business metrics
- Provide a conversational AI analyst on top of the same data
- Ship a multi-page, modular Streamlit product with reusable UI components

---

## Features
- Executive overview & KPIs
- Multi-page analytics: sales, vehicles, location, payments, customers
- Data explorer for ad-hoc queries
- AI Analyst: natural-language questions routed to backend AI endpoint
- Exportable reports and charts (Plotly)
- Clear separation of UI, analysis, API client, and AI orchestration

---

## Architecture (visual)

See `ARCHITECTURE.md` for a detailed architecture document and additional visual diagrams.

Embedded visuals are available in `docs/images/` (SVG). If your viewer does not render Mermaid diagrams, open these SVG assets for a static visual.

---

## How it fits together (mapping to files)
- Entrypoint: `app.py` — Streamlit page router and app config.
- Pages: `pages/*.py` — each file renders a full page (overview, sales_analytics, vehicle_analytics, location_analytics, payment_analytics, ai_analyst, reports, data_explorer, settings).
- API layer:
  - `api/client.py` — HttpClient, centralized error handling and response parsing.
  - `api/car_sales_api.py` — higher-level endpoints and convenience wrappers.
- AI layer:
  - `ai/client.py` — thin wrapper that POSTs text to the backend AI endpoint.
  - `ai/analyst.py` — prompt orchestration, context extraction, response formatting.
- UI components: `components/*` — charts.py, tables.py, filters.py, chat.py, metrics.py, states.py.
- Helpers: `utils/`, `analysis/`, `visualization/`.
- Configuration: `config/settings.py` (reads `.env`), `.env.example`.

---

## How to run it (shortest path)

1. Clone and enter repo
   ```bash
   git clone https://github.com/bikashcode-dev/InsightIq-Application-Python.git
   cd InsightIq-Application-Python
   ```

2. Create virtualenv and install deps
   ```bash
   python -m venv .venv
   source .venv/bin/activate       # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Provide environment variables
   - Copy the template:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and set:
     - SPRING_BOOT_BASE_URL — e.g. http://localhost:8080
     - API_TIMEOUT_SECONDS — (default `8`)
     - AI_TIMEOUT_SECONDS — (default `60`)

4. Start the Streamlit app
   ```bash
   streamlit run app.py
   ```

5. Run tests
   ```bash
   pytest
   ```

---

## Visual assets
- `docs/images/architecture.svg` — static SVG of the high-level architecture (open in browser for best viewing).
- `docs/images/sequence.svg` — static SVG of the AI Analyst sequence flow.

---

## Contributing (short)
- Follow the project style: type hints where reasonable, small unit-tested changes.
- Run tests: `pytest`
- Formatting: Black/Flake8 recommended.

---

## License
Add a LICENSE file to declare a license (MIT recommended).