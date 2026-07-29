"""
api/endpoints.py
-----------------
Defines the two FastAPI route handlers:

  POST /analyze-feedback  — runs a single review through all 4 AI agents
  GET  /top-issues        — returns the most critical issues found so far

The three analysis agents (sentiment, topic, urgency) run in PARALLEL
for speed. The insight agent runs after, once the three results are ready.
"""

import asyncio
import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, field_validator

from agents import analyze_sentiment, classify_topic, classify_urgency, generate_insight

logger = logging.getLogger(__name__)
router = APIRouter()

# ---------------------------------------------------------------------------
# In-memory store for analyzed reviews.
# NOTE: This resets when the server restarts.
# In production, replace with a real database (PostgreSQL, MongoDB, etc.)
# ---------------------------------------------------------------------------
_analyzed_reviews: list[dict] = []

# Priority map for sorting: Higher number = more urgent
_URGENCY_RANK = {"High": 3, "Medium": 2, "Low": 1}


# ---------------------------------------------------------------------------
# Pydantic Models (Request & Response shapes)
# ---------------------------------------------------------------------------

class FeedbackRequest(BaseModel):
    review: str

    @field_validator("review")
    @classmethod
    def review_must_not_be_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Review text cannot be empty.")
        if len(v.strip()) < 5:
            raise ValueError("Review text is too short (minimum 5 characters).")
        return v.strip()


class FeedbackResponse(BaseModel):
    review: str
    sentiment: str
    topic: str
    urgency: str
    insight: str


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post(
    "/analyze-feedback",
    response_model=FeedbackResponse,
    summary="Analyze a single customer review",
    tags=["Analysis"],
)
async def analyze_feedback(request: FeedbackRequest):
    """
    Accepts a customer review and runs it through all 4 AI agents:
    - **Sentiment Agent**: Is the customer Positive, Negative, or Neutral?
    - **Topic Agent**: What is the problem about? (Payment, Login, Crash, etc.)
    - **Urgency Agent**: How fast must this be fixed? (High / Medium / Low)
    - **Insight Generator**: A one-sentence brief for the engineering team.

    The first 3 agents run in parallel. The insight agent runs last.
    """
    review = request.review
    logger.info(f"New review received: '{review[:60]}...'")

    try:
        # Run the 3 worker agents simultaneously (parallel) for speed
        sentiment, topic, urgency = await asyncio.gather(
            asyncio.to_thread(analyze_sentiment, review),
            asyncio.to_thread(classify_topic, review),
            asyncio.to_thread(classify_urgency, review),
        )

        # Boss agent runs after the 3 workers finish
        insight = await asyncio.to_thread(
            generate_insight, review, sentiment, topic, urgency
        )

        result = {
            "review": review,
            "sentiment": sentiment,
            "topic": topic,
            "urgency": urgency,
            "insight": insight,
        }

        # Save to in-memory store for /top-issues
        _analyzed_reviews.append(result)
        logger.info(
            f"Analysis complete — sentiment={sentiment}, topic={topic}, urgency={urgency}"
        )
        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        logger.error(f"Analysis pipeline failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=503,
            detail="The AI analysis service is temporarily unavailable. Please try again shortly.",
        )


@router.get(
    "/top-issues",
    summary="Get the most critical issues found so far",
    tags=["Issues"],
)
async def get_top_issues(limit: int = 10):
    """
    Returns analyzed reviews sorted by urgency (High first),
    then by negative sentiment. Use the `limit` query parameter
    to control how many results to return (default: 10).

    Example: GET /top-issues?limit=5
    """
    if not _analyzed_reviews:
        return {
            "message": "No issues analyzed yet. Use POST /analyze-feedback first.",
            "total_analyzed": 0,
            "showing": 0,
            "issues": [],
        }

    sorted_reviews = sorted(
        _analyzed_reviews,
        key=lambda r: (
            _URGENCY_RANK.get(r["urgency"], 0),
            1 if r["sentiment"] == "Negative" else 0,
        ),
        reverse=True,
    )

    top = sorted_reviews[:limit]

    logger.info(f"Returning {len(top)} top issues out of {len(_analyzed_reviews)} total.")

    return {
        "total_analyzed": len(_analyzed_reviews),
        "showing": len(top),
        "issues": top,
    }
