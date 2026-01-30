# TickTick MCP Server Dockerfile
# Optimized for minimal image size (<200MB target)

FROM python:3.12-slim AS builder

# Install uv for fast dependency management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Set working directory
WORKDIR /app

# Copy dependency files first for better layer caching
COPY pyproject.toml ./

# Create virtual environment and install dependencies
RUN uv venv /app/.venv && \
    . /app/.venv/bin/activate && \
    uv pip install .

# Copy application code
COPY src/ ./src/

# Install the application
RUN . /app/.venv/bin/activate && \
    uv pip install --no-deps .

# --- Production stage ---
FROM python:3.12-slim

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash appuser

# Set working directory
WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /app/.venv /app/.venv

# Copy application code
COPY --from=builder /app/src /app/src

# Create directory for OAuth token persistence
RUN mkdir -p /app/data && chown -R appuser:appuser /app

# Set environment variables
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1
ENV TOKEN_CACHE_PATH=/app/data/.token-oauth

# Expose health check port
EXPOSE 8080

# Switch to non-root user
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')" || exit 1

# Run the MCP server
CMD ["python", "-m", "ticktick_mcp_py.server"]
