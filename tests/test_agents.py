"""
tests/test_agents.py
---------------------
Unit tests for the AI agent functions.

These tests mock the OpenAI API so they run without a real API key
and without making network calls (fast + free to run).

Run with:
    .\\venv\\Scripts\\python.exe -m pytest tests/test_agents.py -v
"""

import pytest
from unittest.mock import MagicMock, patch

from data.loader import clean_review, load_reviews


# ---------------------------------------------------------------------------
# Tests for data/loader.py (no AI involved — pure Python)
# ---------------------------------------------------------------------------

class TestCleanReview:

    def test_valid_review_returns_stripped_text(self):
        result = clean_review("  Great app!  ")
        assert result == "Great app!"

    def test_empty_string_raises_value_error(self):
        with pytest.raises(ValueError, match="empty"):
            clean_review("")

    def test_whitespace_only_raises_value_error(self):
        with pytest.raises(ValueError, match="empty"):
            clean_review("   ")

    def test_long_review_gets_truncated(self):
        long_text = "A" * 3000
        result = clean_review(long_text)
        assert len(result) <= 2003  # 2000 chars + "..."
        assert result.endswith("...")

    def test_normal_length_review_not_truncated(self):
        text = "The app crashed when I tried to pay."
        result = clean_review(text)
        assert result == text
        assert not result.endswith("...")


# ---------------------------------------------------------------------------
# Tests for agents — mocked OpenAI responses
# ---------------------------------------------------------------------------

class TestSentimentAgent:

    @patch("agents.sentiment_agent.client")
    def test_negative_review_returns_negative(self, mock_client):
        # Arrange: simulate OpenAI returning "Negative"
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Negative"
        mock_client.chat.completions.create.return_value = mock_response

        from agents.sentiment_agent import analyze_sentiment
        result = analyze_sentiment("This app is absolutely terrible and keeps crashing!")

        assert result == "Negative"

    @patch("agents.sentiment_agent.client")
    def test_positive_review_returns_positive(self, mock_client):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Positive"
        mock_client.chat.completions.create.return_value = mock_response

        from agents.sentiment_agent import analyze_sentiment
        result = analyze_sentiment("Love this app! Works perfectly!")

        assert result == "Positive"

    @patch("agents.sentiment_agent.client")
    def test_invalid_ai_output_defaults_to_neutral(self, mock_client):
        # If the AI returns something unexpected, default to Neutral
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Very Bad"  # invalid output
        mock_client.chat.completions.create.return_value = mock_response

        from agents.sentiment_agent import analyze_sentiment
        result = analyze_sentiment("Some review text")

        assert result == "Neutral"


class TestTopicAgent:

    @patch("agents.topic_agent.client")
    def test_payment_review_classified_correctly(self, mock_client):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Payment/Checkout"
        mock_client.chat.completions.create.return_value = mock_response

        from agents.topic_agent import classify_topic
        result = classify_topic("I was charged twice for my subscription!")

        assert result == "Payment/Checkout"

    @patch("agents.topic_agent.client")
    def test_invalid_topic_defaults_to_other(self, mock_client):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Something Random"
        mock_client.chat.completions.create.return_value = mock_response

        from agents.topic_agent import classify_topic
        result = classify_topic("Some review")

        assert result == "Other"


class TestUrgencyAgent:

    @patch("agents.urgency_agent.client")
    def test_crash_during_payment_is_high_urgency(self, mock_client):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "High"
        mock_client.chat.completions.create.return_value = mock_response

        from agents.urgency_agent import classify_urgency
        result = classify_urgency("The app crashed during checkout and I lost my money!")

        assert result == "High"

    @patch("agents.urgency_agent.client")
    def test_cosmetic_issue_is_low_urgency(self, mock_client):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Low"
        mock_client.chat.completions.create.return_value = mock_response

        from agents.urgency_agent import classify_urgency
        result = classify_urgency("The button color is a bit off.")

        assert result == "Low"

    @patch("agents.urgency_agent.client")
    def test_invalid_urgency_defaults_to_medium(self, mock_client):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Critical"  # invalid
        mock_client.chat.completions.create.return_value = mock_response

        from agents.urgency_agent import classify_urgency
        result = classify_urgency("Some issue")

        assert result == "Medium"


class TestInsightAgent:

    @patch("agents.insight_agent.client")
    def test_insight_returns_string(self, mock_client):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "High-urgency crash during checkout; fix immediately."
        mock_client.chat.completions.create.return_value = mock_response

        from agents.insight_agent import generate_insight
        result = generate_insight(
            review_text="App crashed at payment step",
            sentiment="Negative",
            topic="Payment/Checkout",
            urgency="High"
        )

        assert isinstance(result, str)
        assert len(result) > 0

    @patch("agents.insight_agent.client")
    def test_insight_uses_fallback_on_api_failure(self, mock_client):
        # Simulate the AI API throwing an error
        mock_client.chat.completions.create.side_effect = Exception("API timeout")

        from agents.insight_agent import generate_insight
        result = generate_insight(
            review_text="App crashed",
            sentiment="Negative",
            topic="Performance/Crash",
            urgency="High"
        )

        # Fallback should kick in — result must still be a non-empty string
        assert isinstance(result, str)
        assert len(result) > 0
        assert "High" in result  # fallback includes urgency
