"""
agents/topic_agent.py
----------------------
Classifies a customer review into a product issue topic cluster.
Returns one of the predefined category labels.
"""

import logging
import time

from openai import OpenAI

logger = logging.getLogger(__name__)
client = OpenAI()

VALID_TOPICS = {
    "Payment/Checkout",
    "Login/Auth",
    "Performance/Crash",
    "UI/UX",
    "Data/Storage",
    "Customer Support",
    "Other",
}


def classify_topic(review_text: str) -> str:
    """
    Classifies the topic/category of a customer review.

    Args:
        review_text: The raw customer review string.

    Returns:
        One of the predefined topic labels.

    Raises:
        Exception: if the OpenAI API call fails.
    """
    start = time.time()

    topics_list = "\n".join(f"- {t}" for t in sorted(VALID_TOPICS))

    prompt = f"""You are a product issue classifier. Read the customer review and assign it to EXACTLY ONE category.

Categories:
{topics_list}

Category Definitions:
- Payment/Checkout: problems with paying, billing, cart, subscriptions, or transactions
- Login/Auth:       can't log in, wrong password, 2FA broken, account access issues
- Performance/Crash: app crashes, freezes, slow loading, white screen, timeouts
- UI/UX:            confusing design, broken buttons, small fonts, layout or accessibility issues
- Data/Storage:     lost data, sync errors, missing saved content, storage problems
- Customer Support: bad support experience, no response, refund issues, broken chat
- Other:            anything that doesn't clearly fit the categories above

Customer Review:
\"\"\"{review_text}\"\"\"

Respond with ONLY the exact category name from the list above:"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=20,
            temperature=0,
        )
        result = response.choices[0].message.content.strip()

        # Validate output
        for valid in VALID_TOPICS:
            if valid.lower() == result.lower():
                result = valid
                break
        else:
            logger.warning(f"Unexpected topic output: '{result}'. Defaulting to 'Other'.")
            result = "Other"

        latency = round(time.time() - start, 2)
        logger.info(f"[TopicAgent] Result='{result}' | Snippet='{review_text[:50]}' | {latency}s")
        return result

    except Exception as e:
        logger.error(f"[TopicAgent] API call failed: {e}")
        raise
