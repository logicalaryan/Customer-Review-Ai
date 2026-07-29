# Dockerfile
# -----------
# Recipe to package the Customer Feedback Intelligence System
# into a Docker container for deployment on any cloud provider.

# --- Base Image ---
# Use the official slim Python image (smaller size, same functionality)
FROM python:3.12-slim

# --- Working Directory ---
# All commands below run inside /app inside the container
WORKDIR /app

# --- Install Dependencies ---
# Copy requirements first so Docker can cache this layer (faster rebuilds)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- Copy Application Code ---
COPY . .

# --- Expose Port ---
# The app listens on port 8000 inside the container
EXPOSE 8000

# --- Start Command ---
# Run the FastAPI server when the container starts
# host=0.0.0.0 makes it accessible from outside the container
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
