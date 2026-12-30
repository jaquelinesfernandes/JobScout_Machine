FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
RUN pip install --no-cache-dir uv && \
    uv pip install --system --no-cache -r pyproject.toml

COPY . .

RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

# Aplica as migrações antes de subir (o plano gratuito do Render não tem etapa de pré-deploy)
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
