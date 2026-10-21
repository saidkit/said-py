# Multi-stage build with uv; non-root runtime user.
FROM python:3.13-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy
COPY --from=ghcr.io/astral-sh/uv:0.13.0 /uv /usr/local/bin/uv
WORKDIR /app

# Dependencies from the lockfile only (cached layer)
FROM base AS deps
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-install-project

# Application
FROM deps AS build
COPY src/ ./src/
RUN uv sync --locked --no-dev

# Runtime
FROM python:3.13-slim AS production
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    ENVIRONMENT=production \
    DATABASE_URL=sqlite+aiosqlite:////app/data/app.db \
    PATH="/app/.venv/bin:$PATH"
RUN useradd -m -u 1000 appuser && install -d -o appuser -g appuser /app/data
WORKDIR /app
COPY --from=build --chown=appuser:appuser /app/.venv /app/.venv
COPY --from=build --chown=appuser:appuser /app/src /app/src
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/v1/health/live')"

# HTTP layer: one worker per container; PostgreSQL schema startup is serialized.
# MCP layer (stdio): python -m app.mcp_server
CMD ["uvicorn", "--factory", "app.main:create_app", "--no-access-log", "--host", "0.0.0.0", "--port", "8000"]
