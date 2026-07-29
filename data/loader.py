"""
data/loader.py
--------------
Handles reading and cleaning customer review data from CSV files.
Validates input so the AI agents never receive empty or invalid text.
"""

import csv
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Max characters to send to the AI (prevents token limit errors)
MAX_REVIEW_LENGTH = 2000


def clean_review(text: str) -> str:
    """
    Cleans and validates a single review string.

    Raises:
        ValueError: if the review is empty or whitespace-only.

    Returns:
        A cleaned, possibly truncated review string.
    """
    if not text or not text.strip():
        raise ValueError("Review text cannot be empty or whitespace-only.")

    text = text.strip()

    # Truncate if too long (prevents AI token limit errors)
    if len(text) > MAX_REVIEW_LENGTH:
        logger.warning(f"Review truncated from {len(text)} to {MAX_REVIEW_LENGTH} characters.")
        text = text[:MAX_REVIEW_LENGTH] + "..."

    return text


def load_reviews(filepath: str = "data/sample_reviews.csv") -> list[dict]:
    """
    Loads reviews from a CSV file.

    Expected CSV columns: review_id, text, source

    Args:
        filepath: Path to the CSV file.

    Returns:
        A list of dicts with keys: review_id, text, source.

    Raises:
        FileNotFoundError: if the file does not exist.
        ValueError: if no valid reviews are found after cleaning.
    """
    path = Path(filepath)

    if not path.exists():
        raise FileNotFoundError(f"Reviews file not found: {filepath}")

    reviews = []
    skipped = 0

    with open(path, encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)

        for row in reader:
            try:
                text = clean_review(row.get("text", ""))
                reviews.append({
                    "review_id": row.get("review_id", "unknown"),
                    "text": text,
                    "source": row.get("source", "manual"),
                })
            except ValueError:
                skipped += 1
                logger.warning(f"Skipping row {row.get('review_id', '?')}: empty or invalid text.")

    if skipped > 0:
        logger.info(f"Loaded {len(reviews)} reviews. Skipped {skipped} empty/invalid rows.")

    if not reviews:
        raise ValueError(f"No valid reviews found in file: {filepath}")

    logger.info(f"Successfully loaded {len(reviews)} reviews from '{filepath}'.")
    return reviews
