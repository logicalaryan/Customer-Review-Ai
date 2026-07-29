"""
agents/urgency_agent.py
------------------------
Rates how urgently a product issue needs to be fixed.
Returns one of: High, Medium, Low.
"""

import logging
import time

from openai import OpenAI

logger = logging.getLogger(__name__)
client = OpenAI()

VALID_URGENCIES = {"High", "Medium", "Low"}


def classify_urgency(review_text: str) -> str:
    """
    Classifies the urgency level of a customer review.

    Args:
        review_text: The raw customer review string.

    Returns:
        One of: "High", "Medium", "Low"

    Raises:
        Exception: if the OpenAI API call fails.
    """
    start = time.time()

    prompt = f"""You are a product urgency classifier. Read the customer review and decide how urgently the engineering team needs to fix this issue.

Urgency Levels:
- High:   Core functionality is broken (payments, login, crashes, data loss). Revenue or user data is at risk. Needs immediate attention.
- Medium: An important feature is broken but users can work around it. Impacts experience significantly. Fix within days.
- Low:    Minor cosmetic or UX issue, nice-to-have improvement, or general praise. Fix when convenient.

Customer Review:
\"\"\"{review_text}\"\"\"

Respond with ONLY one word — High, Medium, or Low:"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=10,
            temperature=0,
        )
        result = response.choices[0].message.content.strip()

        # Validate output
        for valid in VALID_URGENCIES:
            if valid.lower() == result.lower():
                result = valid
                break
        else:
            logger.warning(f"Unexpected urgency output: '{result}'. Defaulting to 'Medium'.")
            result = "Medium"

        latency = round(time.time() - start, 2)
        logger.info(f"[UrgencyAgent] Result='{result}' | Snippet='{review_text[:50]}' | {latency}s")
        return result

    except Exception as e:
        logger.error(f"[UrgencyAgent] API call failed: {e}")
        raise
