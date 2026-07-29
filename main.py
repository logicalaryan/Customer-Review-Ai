"""
main.py
--------
The entry point for the Customer Feedback Intelligence System.

Responsibilities:
  - Loads environment variables (.env file)
  - Configures logging (console + app.log file)
  - Validates required environment variables at startup
  - Creates the FastAPI app with CORS and a global error handler
  - Mounts all API routes

To run locally:
    .\\venv\\Scripts\\activate
    uvicorn main:app --reload

Then visit: http://127.0.0.1:8000/docs
"""

import logging
import os
import sys
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.endpoints import router

# ---------------------------------------------------------------------------
# 1. Load environment variables from .env file FIRST
# ---------------------------------------------------------------------------
load_dotenv()


# ---------------------------------------------------------------------------
# 2. Configure Logging
#    - Writes to both the terminal (stdout) and a file (app.log)
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("app.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# 3. Startup / Shutdown Lifecycle
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs startup checks before the server accepts requests."""
    # --- Startup ---
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.critical(
            "OPENAI_API_KEY is not set! "
            "Create a .env file and add: OPENAI_API_KEY=your_key_here"
        )
        sys.exit(1)

    logger.info("=" * 60)
    logger.info("  Customer Feedback Intelligence System — v1.0.0")
    logger.info("  OPENAI_API_KEY: found ✅")
    logger.info("  Swagger UI: http://127.0.0.1:8000/docs")
    logger.info("=" * 60)

    yield  # Server runs here

    # --- Shutdown ---
    logger.info("Server shutting down. Goodbye!")


# ---------------------------------------------------------------------------
# 4. Create FastAPI App
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Customer Feedback Intelligence System",
    description=(
        "An AI-powered system that analyzes customer reviews using 4 specialized agents:\n\n"
        "- **Sentiment Agent** — detects mood (Positive / Negative / Neutral)\n"
        "- **Topic Agent** — classifies the issue (Payment, Login, Crash, etc.)\n"
        "- **Urgency Agent** — rates priority (High / Medium / Low)\n"
        "- **Insight Generator** — writes a one-sentence brief for the engineering team\n\n"
        "Built with FastAPI + OpenAI."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


# ---------------------------------------------------------------------------
# 5. CORS Middleware
#    Allows a browser-based dashboard to call this API.
#    In production, replace allow_origins=["*"] with your dashboard's domain.
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# 6. Global Exception Handler
#    Catches any unhandled error and returns a safe, generic message.
#    Raw stack traces are NEVER sent to the client (security best practice).
# ---------------------------------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        f"Unhandled exception | {request.method} {request.url} | {exc}",
        exc_info=True,
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."},
    )


# ---------------------------------------------------------------------------
# 7. Mount API Routes
# ---------------------------------------------------------------------------
app.include_router(router)


# ---------------------------------------------------------------------------
# 8. Root Health Check
# ---------------------------------------------------------------------------
@app.get("/", summary="Health check", tags=["System"])
async def root():
    """Returns a simple OK response to confirm the server is running."""
    return {
        "status": "ok",
        "message": "Customer Feedback Intelligence System is running 🚀",
        "docs": "http://127.0.0.1:8000/docs",
    }
