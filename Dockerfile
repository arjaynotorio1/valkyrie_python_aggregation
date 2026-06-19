# iGaming Aggregator - Docker image
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application
COPY app/ ./app/
COPY configs/ ./configs/

# Default: run with bundled config (mock PAM)
ENV CONFIG_PATH=/app/configs/config.yml

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
