"""
agents/__init__.py
-------------------
Exports all four AI agents for easy importing elsewhere in the project.

Usage:
    from agents import analyze_sentiment, classify_topic, classify_urgency, generate_insight
"""

from .sentiment_agent import analyze_sentiment
from .topic_agent import classify_topic
from .urgency_agent import classify_urgency
from .insight_agent import generate_insight

__all__ = [
    "analyze_sentiment",
    "classify_topic",
    "classify_urgency",
    "generate_insight",
]
