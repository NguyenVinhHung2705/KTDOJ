FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:0.11.14 /uv /usr/local/bin/uv
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/app/.venv/bin:$PATH"
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --no-cache
RUN apt-get update && apt-get install -y --no-install-recommends fonts-dejavu-core && rm -rf /var/lib/apt/lists/*
COPY . .
RUN mkdir -p /exchange /testdata && chown 10001:10001 /exchange /testdata && DJANGO_SECRET_KEY=collect-only POSTGRES_DB=local POSTGRES_USER=local POSTGRES_PASSWORD=unused python manage.py collectstatic --noinput --skip-checks
USER 10001:10001
CMD ["gunicorn", "--bind=0.0.0.0:8000", "config.wsgi:application"]
