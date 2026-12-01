FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY Dockerfile .
COPY src/ src/
COPY tests/ tests/
COPY examples/ examples/

CMD ["sh", "-c", "pytest tests/ -v --tb=short && python -m mars_rover.cli examples/mission.json"]
