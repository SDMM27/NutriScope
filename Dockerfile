FROM python:3.12-slim AS dependances

COPY --from=ghcr.io/astral-sh/uv:0.13.6 /uv /usr/local/bin/uv

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --no-managed-python --no-cache

FROM python:3.12-slim

ARG VERSION=dev
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    NUTRISCOPE_VERSION="$VERSION"
LABEL org.opencontainers.image.version="$VERSION"

WORKDIR /app
RUN groupadd --system nutriscope && useradd --system --gid nutriscope --create-home nutriscope \
    && mkdir -p /app/data/extracts

COPY --from=dependances /app/.venv /app/.venv
COPY src/ ./src/
# Le workflow fournit le modèle entraîné avant le build.
COPY models/model.joblib ./models/model.joblib

USER nutriscope
RUN python -c "import duckdb; duckdb.connect().execute('INSTALL postgres')"
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=4s --start-period=30s --retries=3 \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/sante', timeout=2).close()"]
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
