FROM python:3.11-slim

WORKDIR /app
ENV PYTHONPATH=/app
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock alembic.ini ./
COPY alembic ./alembic
COPY app ./app

RUN uv sync --frozen --no-dev

CMD ["/bin/sh", "-c", "uv run alembic upgrade head || (uv run alembic stamp 002_create_refresh_tokens && uv run alembic upgrade head); uv run uvicorn app.main:app --host 0.0.0.0 --port 8001"]
