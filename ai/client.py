from __future__ import annotations

from api.client import HttpClient

MAX_QUESTION_CHARS = 500


class AIClient:
    ENDPOINT = "/api/ai/ask"

    def __init__(self, client: HttpClient):
        self.client = client

    def ask(self, question: str) -> str:
        clean_question = question.strip()
        if not clean_question:
            raise ValueError("Question cannot be empty.")
        if len(clean_question) > MAX_QUESTION_CHARS:
            raise ValueError(f"Question cannot exceed {MAX_QUESTION_CHARS} characters.")
        return self.client.post_text(self.ENDPOINT, clean_question).strip()
