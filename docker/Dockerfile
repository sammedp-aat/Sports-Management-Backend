# ============================================================
#  Dockerfile — production image
#
#  Placeholder. Structure is ready; build once the app is live.
#
#  Build:
#      docker build -f docker/Dockerfile -t sports-backend:latest .
# ============================================================

FROM python:3.12-slim AS builder

# Fail fast on any error in the build pipeline.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install build-time dependencies (if any) here.

# Copy dependency manifests first for better layer caching.
COPY requirements/ requirements/
RUN pip install --no-cache-dir -r requirements/prod.txt

# ------------------------------------------------------------------
# Runtime stage — slim, non-root.
# ------------------------------------------------------------------
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Copy the installed dependencies from the builder stage.
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Application code.
COPY . .

# Container entrypoint (migrations + server bootstrap).
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Non-root user for runtime.
RUN useradd --create-home --uid 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

ENTRYPOINT ["/entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
