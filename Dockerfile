# syntax=docker/dockerfile:1

# =============================================================================
# Builder: resolve and install dependencies from the lockfile
# =============================================================================
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

WORKDIR /app

# Install third-party dependencies first (cached until the lockfile changes)
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-dev

# Then install the project itself (non-editable, so the venv is self-contained)
COPY pyproject.toml uv.lock README.md /app/
COPY src/ /app/src/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-editable

# =============================================================================
# Production runtime: slim image with just the venv
# =============================================================================
FROM python:3.12-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH" \
    PYTHON_TEMPLATE_HOST=0.0.0.0 \
    PYTHON_TEMPLATE_PORT=8000

WORKDIR /app

RUN useradd --create-home --uid 10001 appuser

COPY --from=builder --chown=appuser:appuser /app/.venv /app/.venv

USER appuser

EXPOSE 8000

CMD ["python", "-m", "python_template.api"]

# =============================================================================
# Development runtime (hot reload, dev dependencies, debugpy)
# =============================================================================
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS runtime-dev

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0 \
    PATH="/app/.venv/bin:$PATH" \
    PYTHON_TEMPLATE_HOST=0.0.0.0 \
    PYTHON_TEMPLATE_PORT=8000 \
    PYTHON_TEMPLATE_RELOAD=1 \
    PYTHON_TEMPLATE_LOG_FORMAT=pretty \
    PYTHON_TEMPLATE_DEBUGPY=1 \
    PYTHON_TEMPLATE_DEBUGPY_HOST=0.0.0.0 \
    PYTHON_TEMPLATE_DEBUGPY_PORT=5678 \
    PYDEVD_DISABLE_FILE_VALIDATION=1

WORKDIR /app

RUN useradd --create-home --uid 10001 appuser

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project

# Editable install: /app/src is bind-mounted at runtime for hot reload
COPY pyproject.toml uv.lock README.md /app/
COPY src/ /app/src/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked

USER appuser

EXPOSE 8000
EXPOSE 5678

CMD ["python", "-m", "python_template.api"]
