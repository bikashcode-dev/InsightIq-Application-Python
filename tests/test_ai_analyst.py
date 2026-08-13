from __future__ import annotations

import pytest

from ai.analyst import AIAnalystResult, AnalystService, normalize_ai_response, suggest_follow_up_questions
from ai.client import AIClient, MAX_QUESTION_CHARS
from api.client import BackendUnavailableError


def test_ai_client_uses_existing_backend_ai_endpoint() -> None:
    calls: list[tuple[str, str]] = []

    class FakeHttpClient:
        def post_text(self, path: str, body: str) -> str:
            calls.append((path, body))
            return "  The answer is 42.  "

    client = AIClient(FakeHttpClient())  # type: ignore[arg-type]

    assert client.ask("  How many cars were sold?  ") == "The answer is 42."
    assert calls == [("/api/ai/ask", "How many cars were sold?")]


def test_ai_client_rejects_empty_question() -> None:
    class FakeHttpClient:
        def post_text(self, path: str, body: str) -> str:
            raise AssertionError("Backend should not be called for an empty question.")

    with pytest.raises(ValueError, match="Question cannot be empty"):
        AIClient(FakeHttpClient()).ask("   ")  # type: ignore[arg-type]


def test_ai_client_rejects_overlong_question() -> None:
    class FakeHttpClient:
        def post_text(self, path: str, body: str) -> str:
            raise AssertionError("Backend should not be called for an overlong question.")

    with pytest.raises(ValueError, match="Question cannot exceed"):
        AIClient(FakeHttpClient()).ask("x" * (MAX_QUESTION_CHARS + 1))  # type: ignore[arg-type]


def test_valid_question_preserves_text_only_contract() -> None:
    class FakeAIClient:
        def ask(self, question: str) -> str:
            assert question == "Which brand sold the most?"
            return "Toyota sold the most cars. It leads the current sales ranking."

    result = AnalystService(FakeAIClient()).analyze_question("Which brand sold the most?")  # type: ignore[arg-type]

    assert result.answer.startswith("Toyota")
    assert result.result_type == "text"
    assert result.status == "ok"
    assert result.raw_response_type == "text/plain"
    assert result.supports_visualization is False
    assert result.is_error is False
    assert result.key_findings == ("Toyota sold the most cars.", "It leads the current sales ranking.")
    assert result.follow_up_suggestions


def test_invalid_unrelated_question_response_is_backend_error() -> None:
    result = normalize_ai_response("Tell me a joke", "INVALID - Only table related question allowed")

    assert result.status == "backend_error"
    assert result.is_error is True
    assert result.supports_visualization is False


def test_backend_ai_failure_is_not_swallowed() -> None:
    class FakeAIClient:
        def ask(self, question: str) -> str:
            raise BackendUnavailableError("backend down")

    with pytest.raises(BackendUnavailableError):
        AnalystService(FakeAIClient()).analyze_question("How many cars were sold in 2023?")  # type: ignore[arg-type]


def test_empty_response_is_distinct_state() -> None:
    result = normalize_ai_response("Anything?", "")

    assert result.answer == "The AI endpoint returned an empty response."
    assert result.status == "empty"
    assert result.is_error is True


def test_malformed_non_text_response_is_rejected() -> None:
    result = normalize_ai_response("Which brand sold the most?", {"answer": "not the current contract"})

    assert result.status == "malformed"
    assert result.raw_response_type == "dict"
    assert result.answer == "The AI endpoint returned an unsupported response type."


def test_supported_structured_result_flag_is_ready_for_future_backend_contract() -> None:
    supported = AIAnalystResult("Structured comparison available.", result_type="comparison")
    unsupported = AIAnalystResult("Plain text only.")
    failed = AIAnalystResult("Query failed: - timeout", result_type="comparison", status="backend_error")

    assert supported.supports_visualization is True
    assert unsupported.supports_visualization is False
    assert failed.supports_visualization is False


def test_text_only_result_has_honest_visualization_note() -> None:
    result = normalize_ai_response("How many cars were sold in 2023?", "According to the data, 72 cars were sold in 2023.")

    assert result.result_type == "text"
    assert "text only" in result.visualization_note.lower()


def test_backend_query_failure_marked_as_error() -> None:
    result = normalize_ai_response("Compare 2023 and 2024", "Query failed: - database timeout")

    assert result.status == "backend_error"
    assert result.supports_visualization is False


def test_follow_up_suggestions_are_contextual_and_limited() -> None:
    suggestions = suggest_follow_up_questions(
        "Which brand sold the most cars?",
        "Toyota sold the most cars.",
    )

    assert "Show top 5 brands" in suggestions
    assert len(suggestions) <= 3


def test_follow_up_suggestions_skip_repeating_same_question() -> None:
    suggestions = suggest_follow_up_questions(
        "Which state had the highest sales?",
        "Maharashtra had the highest sales.",
    )

    assert "Which state had the highest sales?" not in suggestions
    assert suggestions
