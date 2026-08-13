from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ai.client import AIClient


@dataclass(frozen=True)
class AIAnalystResult:
    answer: str
    result_type: str = "text"
    status: str = "ok"
    follow_up_suggestions: tuple[str, ...] = ()
    key_findings: tuple[str, ...] = ()
    raw_response_type: str = "text/plain"

    @property
    def supports_visualization(self) -> bool:
        return self.status == "ok" and self.result_type in {"scalar", "time_series", "comparison", "ranking", "distribution", "table"}

    @property
    def is_error(self) -> bool:
        return self.status in {"empty", "backend_error", "malformed"}

    @property
    def visualization_note(self) -> str:
        if self.supports_visualization:
            return "Visualization can be rendered for this structured result."
        return "Visualization is unavailable because the current Spring Boot AI endpoint returns text only."


class AnalystService:
    def __init__(self, ai_client: AIClient):
        self.ai_client = ai_client

    def ask_backend_ai(self, question: str) -> str:
        return self.ai_client.ask(question)

    def analyze_question(self, question: str) -> AIAnalystResult:
        answer = self.ask_backend_ai(question)
        return normalize_ai_response(question, answer)


def normalize_ai_response(question: str, response: Any) -> AIAnalystResult:
    if not isinstance(response, str):
        return AIAnalystResult(
            "The AI endpoint returned an unsupported response type.",
            status="malformed",
            raw_response_type=type(response).__name__,
        )

    answer = response.strip()
    if not answer:
        return AIAnalystResult("The AI endpoint returned an empty response.", status="empty")
    if _looks_like_backend_error(answer):
        return AIAnalystResult(answer=answer, status="backend_error", key_findings=("The backend AI flow did not return a usable sales answer.",))

    return AIAnalystResult(
        answer=answer,
        result_type="text",
        status="ok",
        follow_up_suggestions=suggest_follow_up_questions(question, answer),
        key_findings=extract_text_key_findings(answer),
        raw_response_type="text/plain",
    )


def _looks_like_backend_error(answer: str) -> bool:
    normalized = answer.strip().lower()
    return normalized.startswith("invalid -") or normalized.startswith("query failed:") or "object reference" in normalized


def extract_text_key_findings(answer: str) -> tuple[str, ...]:
    sentences = [part.strip() for part in answer.replace("\n", " ").split(".") if part.strip()]
    if not sentences:
        return (answer.strip(),)
    return tuple(f"{sentence}." for sentence in sentences[:2])


def suggest_follow_up_questions(question: str, answer: str) -> tuple[str, ...]:
    text = f"{question} {answer}".lower()
    suggestions: list[str] = []

    if any(token in text for token in ("brand", "model", "mahindra", "toyota", "hyundai", "tata")):
        suggestions.extend(["Show top 5 brands", "Which model sold the most?", "Compare top brands by year"])
    if any(token in text for token in ("state", "city", "location", "maharashtra", "uttar")):
        suggestions.extend(["Which city had the highest sales?", "Compare sales by state"])
    if any(token in text for token in ("month", "january", "february", "march", "2023", "2024", "year")):
        suggestions.extend(["Compare 2023 and 2024", "Show monthly sales for 2024"])
    if any(token in text for token in ("price", "average")):
        suggestions.append("What was the average price?")

    suggestions.extend(["Which brand sold the most cars?", "Which state had the highest sales?"])
    unique: list[str] = []
    for suggestion in suggestions:
        if suggestion.lower() != question.strip().lower() and suggestion not in unique:
            unique.append(suggestion)
    return tuple(unique[:3])
