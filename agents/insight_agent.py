"""
agents/insight_agent.py
------------------------
The "boss" agent. Takes the outputs from the 3 worker agents and writes
a concise, human-readable summary for the engineering/product team.
Includes a fallback in case the AI call fails.
"""

import logging
import time

from openai import OpenAI

logger = logging.getLogger(__name__)
client = OpenAI()


def generate_insight(
    review_text: str,
    sentiment: str,
    topic: str,
    urgency: str,
) -> str:
    """
    Generates a human-readable insight summary for the engineering team.

    Args:
        review_text: The original customer review.
        sentiment:   Result from sentiment_agent (Positive/Negative/Neutral).
        topic:       Result from topic_agent (e.g. "Payment/Checkout").
        urgency:     Result from urgency_agent (High/Medium/Low).

    Returns:
        A single actionable sentence summarizing the issue.
    """
    start = time.time()

    prompt = f"""You are a senior product manager writing a concise issue brief for the engineering team.

Analysis results for a customer review:
- Sentiment: {sentiment}
- Topic:     {topic}
- Urgency:   {urgency}

Original customer review:
\"\"\"{review_text}\"\"\"

Write ONE clear, actionable sentence (maximum 30 words) for the engineering team.
Rules:
- Be specific about what is broken
- Mention urgency if it is High
- Do NOT repeat the review verbatim
- Do NOT use filler words like "it seems" or "it appears"

Your one-sentence brief:"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=80,
            temperature=0.3,
        )
        result = response.choices[0].message.content.strip()

        latency = round(time.time() - start, 2)
        logger.info(f"[InsightAgent] Urgency={urgency} | Latency={latency}s")
        return result

    except Exception as e:
        logger.error(f"[InsightAgent] API call failed: {e}. Using fallback template.")
        # Graceful fallback — never crash, always return something useful
        return (
            f"[{urgency} urgency] {topic} issue detected. "
            f"Customer sentiment: {sentiment}. "
            f"Review excerpt: \"{review_text[:80]}...\""
        )
