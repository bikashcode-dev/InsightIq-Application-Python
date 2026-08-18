# InsightIQ — Sales Analytics Platform

InsightIQ is a Python-based sales analytics application built on top of an existing Spring Boot backend.

It transforms sales data exposed through REST APIs into interactive analytics, visualizations, business insights, reports, and a natural-language AI analysis experience.

The Python application is responsible for analytics and presentation. Database access remains inside the Spring Boot backend.

---

## What InsightIQ Does

InsightIQ helps users understand vehicle sales through:

- Sales trends and year-over-year performance
- Brand and model performance
- State and city sales distribution
- Fuel-type distribution
- Payment-mode distribution
- Executive business insights
- Interactive charts
- Analytical reports
- Natural-language questions through the AI Analyst
- Contextual follow-up exploration

The application is designed as a multi-page analytics product rather than a single dashboard.

---

## Architecture

InsightIQ follows a layered architecture:

```text
                    ┌──────────────────────┐
                    │      Streamlit       │
                    │     User Interface   │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │   Python Analysis    │
                    │     + Pandas         │
                    └──────────┬───────────┘
                               │
                      Python API Client
                               │
                               ▼
                    ┌──────────────────────┐
                    │     Spring Boot      │
                    │      REST APIs       │
                    └──────────┬───────────┘
                               │
                               ▼
                           MySQL
