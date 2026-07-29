"""
agents/sentiment_agent.py
--------------------------
Analyzes the emotional tone of a customer review.
Returns exactly one of: Positive, Negative, Neutral.
"""

import logging
import time

from openai import OpenAI

logger = logging.getLogger(__name__)
client = OpenAI()  # reads OPENAI_API_KEY from environment automatically

VALID_SENTIMENTS = {"Positive", "Negative", "Neutral"}


def analyze_sentiment(review_text: str) -> str:
    """
    Analyzes the sentiment of a customer review.

    Args:
        review_text: The raw customer review string.

    Returns:
        One of: "Positive", "Negative", "Neutral"

    Raises:
        Exception: if the OpenAI API call fails.
    """
    start = time.time()

    prompt = f"""You are a sentiment analysis expert. Analyze the customer review below and respond with EXACTLY one word.

Rules:
- Positive: customer is happy, satisfied, or praising
- Negative: customer is angry, frustrated, or complaining
- Neutral:  customer is factual, mixed, or just asking a question

Customer Review:
\"\"\"{review_text}\"\"\"

Respond with ONLY one word — Positive, Negative, or Neutral:"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=10,
            temperature=0,  # deterministic output
        )
        result = response.choices[0].message.content.strip()

        # Validate output against allowed values
        for valid in VALID_SENTIMENTS:
            if valid.lower() == result.lower():
                result = valid
                break
        else:
            logger.warning(f"Unexpected sentiment output: '{result}'. Defaulting to 'Neutral'.")
            result = "Neutral"

        latency = round(time.time() - start, 2)
        logger.info(f"[SentimentAgent] Result='{result}' | Snippet='{review_text[:50]}' | {latency}s")
        return result

    except Exception as e:
        logger.error(f"[SentimentAgent] API call failed: {e}")
        raise
