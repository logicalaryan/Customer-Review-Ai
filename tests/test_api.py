"""
tests/test_api.py
------------------
Integration tests for the FastAPI endpoints.

Uses FastAPI's TestClient to send fake HTTP requests without
needing to start a real server. Also mocks the AI agents so
tests don't make real OpenAI API calls.

Run with:
    .\\venv\\Scripts\\python.exe -m pytest tests/test_api.py -v
"""

import os
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

# Set a fake API key so main.py startup check doesn't exit
os.environ["OPENAI_API_KEY"] = "sk-test-fake-key-for-testing"

from main import app

client = TestClient(app)


# ---------------------------------------------------------------------------
# Helper: mock all 4 agents so tests never call OpenAI
# ---------------------------------------------------------------------------
def mock_agents(sentiment="Negative", topic="Performance/Crash", urgency="High",
                insight="High-urgency crash reported; fix immediately."):
    """Returns a context manager that patches all 4 agents at once."""
    return [
        patch("api.endpoints.analyze_sentiment", return_value=sentiment),
        patch("api.endpoints.classify_topic", return_value=topic),
        patch("api.endpoints.classify_urgency", return_value=urgency),
        patch("api.endpoints.generate_insight", return_value=insight),
    ]


# ---------------------------------------------------------------------------
# Health Check
# ---------------------------------------------------------------------------

class TestHealthCheck:

    def test_root_returns_ok(self):
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


# ---------------------------------------------------------------------------
# POST /analyze-feedback
# ---------------------------------------------------------------------------

class TestAnalyzeFeedback:

    def test_valid_review_returns_200_with_correct_schema(self):
        patches = mock_agents()
        with patches[0], patches[1], patches[2], patches[3]:
            response = client.post(
                "/analyze-feedback",
                json={"review": "The app crashed when I tried to checkout!"}
            )

        assert response.status_code == 200
        data = response.json()

        # Check all required fields are present
        assert "review" in data
        assert "sentiment" in data
        assert "topic" in data
        assert "urgency" in data
        assert "insight" in data

        # Check values
        assert data["sentiment"] == "Negative"
        assert data["topic"] == "Performance/Crash"
        assert data["urgency"] == "High"

    def test_empty_review_returns_422(self):
        response = client.post(
            "/analyze-feedback",
            json={"review": ""}
        )
        assert response.status_code == 422  # Pydantic validation error

    def test_whitespace_only_review_returns_422(self):
        response = client.post(
            "/analyze-feedback",
            json={"review": "   "}
        )
        assert response.status_code == 422

    def test_too_short_review_returns_422(self):
        response = client.post(
            "/analyze-feedback",
            json={"review": "Bad"}  # less than 5 chars
        )
        assert response.status_code == 422

    def test_missing_review_field_returns_422(self):
        response = client.post(
            "/analyze-feedback",
            json={}  # missing the "review" key entirely
        )
        assert response.status_code == 422

    def test_ai_failure_returns_503(self):
        with patch("api.endpoints.analyze_sentiment", side_effect=Exception("OpenAI down")):
            response = client.post(
                "/analyze-feedback",
                json={"review": "The app keeps crashing on my phone!"}
            )
        assert response.status_code == 503
        assert "unavailable" in response.json()["detail"].lower()


# ---------------------------------------------------------------------------
# GET /top-issues
# ---------------------------------------------------------------------------

class TestTopIssues:

    def test_top_issues_returns_200(self):
        response = client.get("/top-issues")
        assert response.status_code == 200

    def test_top_issues_returns_correct_schema(self):
        response = client.get("/top-issues")
        data = response.json()

        assert "total_analyzed" in data
        assert "showing" in data
        assert "issues" in data
        assert isinstance(data["issues"], list)

    def test_top_issues_sorted_by_urgency(self):
        """
        Submit a Low urgency review then a High urgency review.
        The High urgency one should appear first in /top-issues.
        """
        # Submit a Low urgency review
        low_patches = mock_agents(sentiment="Neutral", topic="UI/UX", urgency="Low",
                                   insight="Minor UI issue.")
        with low_patches[0], low_patches[1], low_patches[2], low_patches[3]:
            client.post("/analyze-feedback", json={"review": "The font is slightly small."})

        # Submit a High urgency review
        high_patches = mock_agents(sentiment="Negative", topic="Payment/Checkout", urgency="High",
                                    insight="Critical payment crash.")
        with high_patches[0], high_patches[1], high_patches[2], high_patches[3]:
            client.post("/analyze-feedback", json={"review": "Crashed during payment!"})

        response = client.get("/top-issues")
        issues = response.json()["issues"]

        # Find the positions
        urgencies = [i["urgency"] for i in issues]
        if "High" in urgencies and "Low" in urgencies:
            assert urgencies.index("High") < urgencies.index("Low"), \
                "High urgency issues should appear before Low urgency issues"

    def test_top_issues_limit_parameter(self):
        response = client.get("/top-issues?limit=2")
        data = response.json()
        assert data["showing"] <= 2
