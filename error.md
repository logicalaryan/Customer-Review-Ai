# ⚠️ Customer Feedback Intelligence System: Error Reference

This document catalogues **all possible errors** that can occur in the Customer Feedback Intelligence System, grouped by the component or layer in which they originate. Each entry includes the error name, cause, impact, and suggested resolution.

---

## 🗂️ Table of Contents

1. [Data Ingestion Errors](#1-data-ingestion-errors)
2. [AI Agent Errors](#2-ai-agent-errors)
3. [FastAPI / API Layer Errors](#3-fastapi--api-layer-errors)
4. [Environment & Configuration Errors](#4-environment--configuration-errors)
5. [Docker & Deployment Errors](#5-docker--deployment-errors)
6. [Monitoring & Logging Errors](#6-monitoring--logging-errors)
7. [General / Cross-Cutting Errors](#7-general--cross-cutting-errors)

---

## 1. 📥 Data Ingestion Errors

These errors occur during **Step 2** of the build plan — reading, loading, and cleaning customer review data.

| # | Error | Cause | Impact | Resolution |
|---|-------|-------|--------|-----------|
| 1.1 | `FileNotFoundError` | The CSV/data file path is incorrect or the file doesn't exist | System crashes; no data to process | Validate the file path at startup; show a clear error message |
| 1.2 | `EmptyFileError` | The data file exists but contains zero reviews | Agents have nothing to analyze | Check file size before loading; return a user-friendly message |
| 1.3 | `MalformedCSVError` | CSV file has missing columns, broken rows, or wrong delimiters | Data loader fails mid-way or produces garbled input | Validate schema on load; skip/log bad rows instead of crashing |
| 1.4 | `UnicodeDecodeError` | Review text contains special characters (emojis, non-ASCII) the loader can't read | Entire file read fails | Use `encoding='utf-8'` with error handling (`errors='replace'`) |
| 1.5 | `EmptyReviewError` | A customer submitted a blank/whitespace-only review | AI agents receive empty input and may produce nonsense output | Strip and validate text before sending to agents; reject empty inputs |
| 1.6 | `ReviewTooLongError` | A review exceeds the AI model's token limit (e.g., 4096 tokens for some models) | API call to the AI model fails with a token limit error | Truncate or chunk long reviews before sending to agents |
| 1.7 | `UnsupportedLanguageError` | Review is submitted in a language the AI prompt is not designed for | Agent returns incorrect or meaningless sentiment/topic | Detect language upfront; either reject or note in the response |

---

## 2. 🧠 AI Agent Errors

These errors occur during **Step 3** — when the four AI agents (Sentiment, Topic Clustering, Urgency Classifier, Insight Generator) are running.

### 2a. Connectivity & API Errors

| # | Error | Cause | Impact | Resolution |
|---|-------|-------|--------|-----------|
| 2.1 | `AIConnectionError` | The system cannot reach the AI provider (OpenAI, Gemini, Claude) — network is down | All agents fail; no analysis possible | Implement retry logic with exponential backoff; return `503 Service Unavailable` |
| 2.2 | `AuthenticationError` (401) | The API key is invalid, expired, or not set | Every AI call fails immediately | Validate the API key at startup; log a clear error message |
| 2.3 | `RateLimitExceeded` (429) | Too many requests sent to the AI provider in a short time | Requests are throttled or dropped | Implement rate limiting and a queue; use exponential backoff on retries |
| 2.4 | `APIQuotaExhausted` | The monthly/daily AI usage quota has been maxed out | System becomes completely non-functional | Monitor token usage (Step 7); set billing alerts on the AI provider dashboard |
| 2.5 | `RequestTimeout` | The AI model takes too long to respond | The user's request hangs indefinitely | Set a request timeout (e.g., 30s); return a graceful timeout message |

### 2b. Output Quality Errors (Hallucinations & Bad Responses)

| # | Error | Cause | Impact | Resolution |
|---|-------|-------|--------|-----------|
| 2.6 | `HallucinationError` | The AI invents facts not present in the review (as warned in Step 3) | Inaccurate urgency/sentiment labels mislead the team | Use strict, well-structured prompts; validate AI output format |
| 2.7 | `InvalidSentimentError` | Sentiment Agent returns a value outside `[Positive, Negative, Neutral]` | Downstream logic breaks if it expects only those three values | Validate AI response against an enum; default to `Neutral` if invalid |
| 2.8 | `InvalidUrgencyLevelError` | Urgency Classifier returns a value outside `[Low, Medium, High]` | Priority sorting fails or produces incorrect orderings | Validate output; default to `Medium` if unrecognized |
| 2.9 | `EmptyAgentResponseError` | The AI model returns an empty string or `null` | Insight Generator has nothing to summarize | Retry the specific agent; log the failure and skip the review |
| 2.10 | `JSONParseError` | The AI was asked to return structured JSON but returned plain text or malformed JSON | Parsing the response crashes the application | Wrap all AI responses in a `try/except` JSON parse block; use prompt engineering to enforce JSON output |
| 2.11 | `InsightGeneratorFailure` | The boss agent (Insight Generator) fails to produce a final summary | No human-readable report is created | Fallback to a template-based summary using the three individual agent outputs |
| 2.12 | `AgentTimeoutError` | One of the three parallel agents (Sentiment, Topic, Urgency) takes too long | The Insight Generator must wait indefinitely | Set per-agent timeouts; if one agent times out, proceed with the others and mark the missing field as `unknown` |

---

## 3. 🔌 FastAPI / API Layer Errors

These errors occur during **Step 4** — when the web server handles HTTP requests.

| # | Error | Cause | Impact | Resolution |
|---|-------|-------|--------|-----------|
| 3.1 | `422 Unprocessable Entity` | Request body is missing required fields or has wrong data types (e.g., sending a number instead of text) | FastAPI rejects the request before it reaches the agents | FastAPI handles this automatically via Pydantic models; return clear validation messages |
| 3.2 | `400 Bad Request` | The review text is empty, null, or contains only whitespace | Invalid input passed to agents | Add manual input validation in the route handler before calling agents |
| 3.3 | `404 Not Found` | Client hits an endpoint that doesn't exist (e.g., `/analyize-feedback` with a typo) | Confusing error for the client | Return a descriptive 404 message; document all valid endpoints |
| 3.4 | `500 Internal Server Error` | An unhandled exception occurs inside a route handler | The server crashes or returns a generic error | Wrap all route logic in `try/except`; return a structured error response, never expose stack traces |
| 3.5 | `503 Service Unavailable` | The AI provider is down and all retries have failed | The `/analyze-feedback` endpoint cannot function | Return a `503` with a `Retry-After` header; log the outage |
| 3.6 | `CORSError` | A browser-based dashboard tries to call the API but CORS headers are not configured | The dashboard is completely blocked from talking to the API | Add `CORSMiddleware` to the FastAPI app with appropriate origins |
| 3.7 | `TopIssuesEmptyError` | `/top-issues` is called before any feedback has been analyzed | Returns an empty list, which may confuse the user | Return an informative message like `"No issues analyzed yet"` with a `200 OK` or `204 No Content` |
| 3.8 | `ServerStartupError` | The Uvicorn server fails to start (e.g., port already in use) | The entire API is inaccessible | Check for port conflicts; use a configurable port via environment variable |

---

## 4. 🔧 Environment & Configuration Errors

These errors occur during **Step 1** and throughout the system — related to setup, secrets, and dependencies.

| # | Error | Cause | Impact | Resolution |
|---|-------|-------|--------|-----------|
| 4.1 | `MissingEnvVariableError` | `.env` file is missing or the `OPENAI_API_KEY` variable is not set | AI agents cannot authenticate; entire system is broken | Check for required env vars at startup using `python-dotenv`; fail fast with a clear message |
| 4.2 | `VirtualEnvironmentError` | Dependencies are installed globally instead of in the `venv`, causing version conflicts | Unpredictable behavior from mismatched library versions | Always activate the virtual environment before running; document activation steps |
| 4.3 | `DependencyMissingError` | A required library (e.g., `fastapi`, `uvicorn`, `openai`) is not installed | Import errors crash the application at startup | Run `pip install -r requirements.txt` as part of the setup; pin versions in `requirements.txt` |
| 4.4 | `DependencyVersionConflict` | Two installed libraries require incompatible versions of the same dependency | Subtle runtime bugs or `ImportError` on startup | Pin exact versions in `requirements.txt`; use `pip freeze` to lock versions |
| 4.5 | `GitSecretLeakError` | The `.env` file (containing the API key) is accidentally committed to Git | The API key is exposed publicly; can lead to unauthorized charges | Add `.env` to `.gitignore` immediately; rotate the exposed API key |

---

## 5. 🐳 Docker & Deployment Errors

These errors occur during **Step 6** — containerizing and deploying the application.

| # | Error | Cause | Impact | Resolution |
|---|-------|-------|--------|-----------|
| 5.1 | `DockerBuildError` | The `Dockerfile` has a syntax error or references a file that doesn't exist | The Docker image cannot be built | Read the Docker build log carefully; fix the specific failing `RUN` or `COPY` step |
| 5.2 | `ContainerStartupFailure` | The app crashes immediately when the Docker container starts | The deployed service is dead on arrival | Test locally with `docker run` before pushing to cloud; check container logs with `docker logs` |
| 5.3 | `MissingEnvVarInContainer` | The `.env` file was not passed into the Docker container (since it's `.gitignore`d) | AI agents fail to authenticate inside the container | Pass secrets via the cloud provider's environment variable settings, not the `.env` file |
| 5.4 | `PortMappingError` | The port exposed in the `Dockerfile` doesn't match the port the cloud service is configured to listen on | The API is running but inaccessible from the internet | Ensure the `EXPOSE` port in `Dockerfile` matches the cloud provider's port configuration |
| 5.5 | `CloudDeploymentTimeout` | The deployment to Render/AWS takes too long or times out | The new version is not live; old version may still be running | Check cloud provider logs; re-trigger the deployment |

---

## 6. 📈 Monitoring & Logging Errors

These errors occur during **Step 7** — keeping the system healthy over time.

| # | Error | Cause | Impact | Resolution |
|---|-------|-------|--------|-----------|
| 6.1 | `LogWriteError` | The application cannot write to the log file (e.g., permissions issue or disk full) | Silent failures — bugs go undetected | Ensure the log directory exists and has write permissions; monitor disk space |
| 6.2 | `UnexpectedAICostSpike` | A bug causes the system to call the AI API in an infinite loop or far more than expected | Massive, unexpected billing charges | Set hard usage caps on the AI provider dashboard; monitor call counts in logs |
| 6.3 | `AIAccuracyDegradation` | The AI model (or its prompts) starts producing worse results over time | Bad sentiment/urgency labels mislead the product team | Periodically re-test agents with known reviews; update prompts as described in Step 7 |
| 6.4 | `NoAlertingConfigured` | The system has no monitoring alerts set up | Outages and performance issues go unnoticed until users complain | Integrate an alerting tool (e.g., Sentry, Datadog, or simple email alerts) |

---

## 7. ⚡ General / Cross-Cutting Errors

These errors can appear anywhere in the system.

| # | Error | Cause | Impact | Resolution |
|---|-------|-------|--------|-----------|
| 7.1 | `UnhandledException` | A code path that was not anticipated raises an uncaught error | The server crashes or returns a confusing message | Use a global exception handler in FastAPI; always log unhandled exceptions |
| 7.2 | `ConcurrencyError` | Multiple requests arrive at the same time and share mutable state (e.g., a shared list) | Data corruption or incorrect results | Use thread-safe data structures or a proper database instead of in-memory lists |
| 7.3 | `MemoryOverflowError` | Too many reviews are loaded into memory at once | The server runs out of RAM and crashes | Process reviews in batches/streams instead of loading everything at once |
| 7.4 | `NetworkTimeoutError` | A network call (to the AI API or any external service) hangs indefinitely | The request never completes; the server appears frozen | Always set explicit timeouts on all `httpx` / `requests` / SDK calls |
| 7.5 | `DataRaceOnTopIssues` | A write to the top-issues store and a read from `/top-issues` happen simultaneously | Partial or inconsistent data is returned | Use async locks or a proper database with transaction support |

---

## ✅ Error Handling Best Practices Summary

| Practice | Why It Matters |
|----------|----------------|
| Fail fast on startup (missing env vars, bad config) | Catch problems before real users hit them |
| Use `try/except` around every AI call | AI APIs are external and unreliable |
| Never expose raw stack traces in API responses | Security risk; confuses end users |
| Log everything with structured logs | Essential for debugging production issues |
| Validate all inputs before processing | Prevents garbage-in → garbage-out |
| Add `.env` to `.gitignore` immediately | Prevents accidental API key exposure |
| Set timeouts on all external calls | Prevents the system from hanging forever |
| Implement retry with exponential backoff | Handles transient AI API failures gracefully |
