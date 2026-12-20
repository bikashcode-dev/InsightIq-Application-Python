<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:F63366,50:1a1a2e,100:0f3460&height=220&section=header&text=InsightIQ%20%E2%80%94%20Python%20Frontend&fontSize=48&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Streamlit%20Analytics%20Workspace%20for%20the%20InsightIQ%20Spring%20Boot%20Backend&descAlignY=58&descSize=17" width="100%"/>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&duration=3000&pause=800&color=F63366&center=true&vCenter=true&width=780&lines=Sales+Data+%E2%86%92+Dashboards+%E2%86%92+Natural-Language+AI+Analyst;10+Streamlit+Pages+%C2%B7+9+Backend+Endpoints+%C2%B7+55+Unit+Tests;Cached%2C+Typed%2C+Error-Handled+API+%26+AI+Layers" alt="Typing SVG" />

<br/>

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Charts-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-55%20tests-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-brightgreen?style=for-the-badge)

<br/>

[![Stars](https://img.shields.io/github/stars/bikashcode-dev/InsightIq-Application-Python?style=for-the-badge&color=yellow)](https://github.com/bikashcode-dev/InsightIq-Application-Python/stargazers)
[![Forks](https://img.shields.io/github/forks/bikashcode-dev/InsightIq-Application-Python?style=for-the-badge&color=blue)](https://github.com/bikashcode-dev/InsightIq-Application-Python/forks)
[![Last Commit](https://img.shields.io/github/last-commit/bikashcode-dev/InsightIq-Application-Python?style=for-the-badge&color=orange)](https://github.com/bikashcode-dev/InsightIq-Application-Python/commits)

</div>

InsightIQ (Python side) is a **Streamlit analytics frontend** that talks to the InsightIQ Spring Boot backend over REST and turns raw vehicle sales data into interactive dashboards, charts, and a conversational **AI Analyst**.

It is built as a **modular, testable Streamlit product** — not a single monolithic script — with clean separation between UI, data analysis, API access, and AI orchestration.

---

## 📌 Table of Contents

- [Highlights](#-highlights)
- [Architecture](#-architecture)
- [Request Lifecycle — Dashboard Page](#-request-lifecycle--dashboard-page)
- [AI Analyst Flow](#-ai-analyst-flow)
- [Error Handling Strategy](#-error-handling-strategy)
- [Project Layout](#-project-layout)
- [Page Status](#-page-status)
- [Tech Stack](#️-tech-stack)
- [Getting Started](#-getting-started)
- [Testing](#-testing)
- [Configuration](#-configuration)
- [Roadmap](#-roadmap)

---

## ✨ Highlights

<table>
<tr>
<td width="50%" valign="top">

- 🖥️ **10-page Streamlit app** with sidebar navigation
- 📊 Executive KPIs + Sales / Vehicle / Location / Payment analytics
- 💬 **AI Analyst** — ask sales questions in plain English
- ♻️ Reusable UI components (charts, tables, filters, chat, metrics)

</td>
<td width="50%" valign="top">

- 🌐 Typed `HttpClient` with a centralized, contract-checked `ApiResponse` parser
- ⚡ `st.cache_data` / `st.cache_resource` caching layer for every backend call
- 🧪 **55 unit tests** across API parsing, analysis, and AI normalization
- 🔐 Validated `.env` config (URL scheme/host checks, positive-timeout checks)

</td>
</tr>
</table>

---

## 🏗 Architecture

```mermaid
flowchart LR
    subgraph UI["🖥️ Streamlit UI — app.py"]
        NAV[Sidebar Navigation]
        PAGES["10 Pages<br/>overview · sales · vehicle · location<br/>payment · ai_analyst · reports<br/>data_explorer · customer_insights · settings"]
        COMP["Reusable Components<br/>charts · tables · filters · chat · metrics · states"]
    end

    subgraph Logic["🧮 Analysis Layer"]
        ANALYSIS["analysis/*<br/>overview · sales · vehicle<br/>location · payment · insights"]
        VIZ["visualization/*<br/>Plotly chart builders"]
        UTIL["utils/*<br/>formatting · dataframe · validation · cache"]
    end

    subgraph API["🌐 API Layer"]
        CLIENT["api/client.py<br/>HttpClient + ApiResponse parser"]
        CARAPI["api/car_sales_api.py<br/>9 typed endpoint wrappers"]
    end

    subgraph AI["🤖 AI Layer"]
        AICLIENT["ai/client.py<br/>AIClient.ask"]
        ANALYST["ai/analyst.py<br/>AnalystService · response normalizer"]
    end

    subgraph Backend["☕ Spring Boot Backend"]
        REST[("REST API<br/>/api/car-sales/*<br/>/api/ai/ask")]
    end

    NAV --> PAGES --> COMP
    PAGES --> ANALYSIS --> VIZ
    ANALYSIS --> UTIL
    PAGES --> CARAPI --> CLIENT
    PAGES --> ANALYST --> AICLIENT --> CLIENT
    CLIENT -->|HTTP / JSON| REST

    style UI fill:#1a1a2e,stroke:#F63366,color:#fff
    style Logic fill:#16213e,stroke:#FFD43B,color:#fff
    style API fill:#0f3460,stroke:#4EA8DE,color:#fff
    style AI fill:#0f3460,stroke:#F63366,color:#fff
    style Backend fill:#16213e,stroke:#6DB33F,color:#fff
```

---

## 🔄 Request Lifecycle — Dashboard Page

```mermaid
sequenceDiagram
    actor User
    participant Page as pages/overview.py
    participant Cache as utils/cache.py
    participant API as api/car_sales_api.py
    participant HTTP as api/client.HttpClient
    participant BE as Spring Boot Backend

    User->>Page: Open "Executive Overview"
    Page->>Cache: load_yearly_sales_response()
    Cache->>API: get_yearly_sales_response()
    API->>HTTP: GET /api/car-sales/yearly-count
    HTTP->>BE: HTTP request (timeout-bound)
    BE-->>HTTP: JSON { success, message, data, statusCode }
    HTTP->>HTTP: parse_api_response() — validate contract
    HTTP-->>API: ApiResponse
    API-->>Cache: ApiResponse (cached 60s)
    Cache-->>Page: ApiResponse
    Page->>Page: yearly_sales_to_dataframe()
    alt Backend unreachable / bad contract
        Page-->>User: ⚠️ Friendly backend-error state
    else Data OK but empty
        Page-->>User: 📭 Empty-state message
    else Data OK
        Page->>Page: Build KPIs + Plotly charts
        Page-->>User: 📊 Executive dashboard
    end
```

---

## 💬 AI Analyst Flow

```mermaid
flowchart TD
    Q["💬 User types a question<br/>e.g. 'Which brand sold the most cars?'"] --> V{Validate}
    V -->|Empty or > 500 chars| Rej["🚫 Rejected client-side"]
    V -->|Valid| POST["POST /api/ai/ask<br/>(text/plain body)"]
    POST --> BE[☕ Spring Boot AI Endpoint]
    BE --> RESP["Raw text response"]
    RESP --> NORM["normalize_ai_response()"]
    NORM --> ERR{Looks like a<br/>backend error string?}
    ERR -->|Yes| Fail["⚠️ status = backend_error"]
    ERR -->|No, empty| Empty["📭 status = empty"]
    ERR -->|No, valid| OK["✅ status = ok"]
    OK --> FU["suggest_follow_up_questions()<br/>keyword-matched (brand/state/month/price)"]
    OK --> KF["extract_text_key_findings()<br/>first 2 sentences"]
    FU --> UI["💬 Chat bubble + follow-up chips"]
    KF --> UI

    style Rej fill:#e94560,color:#fff
    style Fail fill:#e94560,color:#fff
    style Empty fill:#FFD43B,color:#000
    style OK fill:#4EA8DE,color:#000
    style UI fill:#F63366,color:#fff
```

---

## 🛡 Error Handling Strategy

Every backend call flows through one `HttpClient`, so failure modes are handled **once**, consistently, across all 10 pages:

| Failure | Raised As | User Sees |
|---|---|---|
| Backend down / connection refused | `BackendUnavailableError` | "Please start the Spring Boot service and try again." |
| Request exceeds timeout | `BackendUnavailableError` | "Backend request timed out." |
| Non-2xx HTTP status | `ApiHttpError` | Extracted backend `message`, or raw status |
| Response isn't valid JSON | `InvalidJsonError` | "Backend returned invalid JSON content." |
| JSON doesn't match `ApiResponse` contract | `InvalidApiResponseError` | Names the exact missing/invalid field |
| Successful call, empty dataset | *(not an error)* | Dedicated empty-state component |

---

## 📁 Project Layout

```text
InsightIq-Application-Python/
├── app.py                     # Entrypoint — page router + global CSS/config
├── config/
│   └── settings.py            # Validated .env-driven Settings (URL, timeouts)
├── api/
│   ├── client.py               # HttpClient + ApiResponse contract parser
│   └── car_sales_api.py        # 9 typed wrappers over /api/car-sales/*
├── ai/
│   ├── client.py                # AIClient — POSTs question text to /api/ai/ask
│   └── analyst.py               # AnalystService — normalizes + enriches AI replies
├── analysis/                  # overview · sales · vehicle · location · payment · insights
├── visualization/             # Plotly chart builders per domain
├── components/                # charts · tables · filters · chat · metrics · states (UI)
├── utils/                     # cache.py · formatting.py · dataframe.py · validation.py
├── pages/                     # 10 Streamlit pages (see status table below)
└── tests/                     # 55 unit tests (pytest)
```

---

## 📄 Page Status

| Page | Status | Notes |
|---|---|---|
| Executive Overview | ✅ Live | KPIs + multi-chart dashboard from live backend data |
| Sales Analytics | ✅ Live | Yearly / monthly sales breakdowns |
| Vehicle Analytics | ✅ Live | Brand, model & fuel-type breakdowns |
| Location Analytics | ✅ Live | State & city sales breakdowns |
| Payment Analytics | ✅ Live | Payment-mode distribution |
| AI Analyst | ✅ Live | Conversational Q&A over sales data with follow-ups |
| Settings | ✅ Live | Runtime configuration view |
| Customer Insights | 🚧 Planned | UI placeholder — backend endpoint not yet available |
| Reports & Insights | 🚧 Planned | UI placeholder — saved reports coming soon |
| Data Explorer | 🚧 Planned | UI placeholder — record-level explorer coming soon |

---

## ⚙️ Tech Stack

<div align="center">

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![Requests](https://img.shields.io/badge/Requests-HTTP-2C5CB0?style=flat-square)
![python-dotenv](https://img.shields.io/badge/python--dotenv-Config-ECD53F?style=flat-square)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)

</div>

---

## 🚀 Getting Started

```bash
# 1. Clone and enter the repo
git clone https://github.com/bikashcode-dev/InsightIq-Application-Python.git
cd InsightIq-Application-Python

# 2. Create a virtual environment
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# then edit .env → SPRING_BOOT_BASE_URL, API_TIMEOUT_SECONDS, AI_TIMEOUT_SECONDS

# 5. Run the app (Spring Boot backend must be running)
streamlit run app.py
```

> ℹ️ This is a **frontend-only** repo — it expects the [InsightIQ Spring Boot backend](https://github.com/bikashcode-dev/InsightIq-Application-Backend) running at `SPRING_BOOT_BASE_URL` (default `http://localhost:8080`).

---

## 🧪 Testing

```bash
pytest
```

55 tests cover: API response contract validation, HTTP client error paths, dataframe/analysis transforms (overview, sales, vehicle, location, payment), AI response normalization, and settings validation.

---

## 🔧 Configuration

| Variable | Default | 
|---|---|---|
| `SPRING_BOOT_BASE_URL` | `http://localhost:8080` | Base URL of the backend; validated as a proper `http(s)` URL |
| `API_TIMEOUT_SECONDS` | `8` | Timeout for standard data endpoints |
| `AI_TIMEOUT_SECONDS` | `60` | Timeout for the AI Analyst endpoint (LLM calls are slower) |

---

## 🔮 Roadmap

- [ ] Implement **Customer Insights** page against a real backend endpoint
- [ ] Implement **Reports & Insights** (saved/exportable reports)
- [ ] Implement **Data Explorer** (record-level ad-hoc querying)
- [ ] Structured AI responses (charts driven by AI answers, not just text)
- [ ] CI workflow to run `pytest` on every push
- [ ] agent tools with spring backend future well be update 

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f3460,100:F63366&height=120&section=footer" width="100%"/>

</div>
