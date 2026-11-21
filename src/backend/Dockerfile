# # syntax = docker/dockerfile:1.4

# FROM tiangolo/uvicorn-gunicorn-fastapi:python3.11-slim AS builder
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# LITE flag: build the app with minimal dependencices
ARG LITE = false

# install postgres client if not LITE version
RUN if [ "$LITE" != "true" ]; then \
      apt-get update \
      && apt-get install -y --no-install-recommends postgresql-client \
      && rm -rf /var/lib/apt/lists/*; \
    fi

# # Install system dependencies
# RUN apt-get update && apt-get install -y \
#     postgresql-client \
#     && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run migrations and start server
# CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
CMD ["sh", "-c", "alembic -c app/core/database/alembic.ini upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
