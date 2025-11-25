# Use a slim Python base image
FROM python:3.11-slim AS base

# Ensure stdout/stderr are unbuffered
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install system dependencies (if needed later you can add build tools here)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy project metadata first to leverage Docker layer cache
COPY pyproject.toml README.md ./

# Copy source code
COPY src ./src

# Install the application (runtime deps only, not dev tools)
RUN pip install --no-cache-dir .

# Expose default FastAPI/uvicorn port
EXPOSE 8000

# Default command: run the FastAPI app
CMD ["python", "-m", "uvicorn", "async_playground.api:app", "--host", "0.0.0.0", "--port", "8000"]
