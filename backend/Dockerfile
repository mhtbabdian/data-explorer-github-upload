FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /srv/data-explorer

RUN adduser --disabled-password --gecos "" appuser

COPY backend/requirements.txt backend/requirements.txt
COPY data_pipeline/requirements.txt data_pipeline/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt -r data_pipeline/requirements.txt

COPY backend backend
COPY data_pipeline data_pipeline
COPY sql sql
COPY pyproject.toml pyproject.toml

USER appuser

EXPOSE 8000

CMD ["gunicorn", "backend.app.main:app", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8000", "--workers", "2"]
