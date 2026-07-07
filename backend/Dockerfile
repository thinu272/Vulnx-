FROM python:3.12-slim AS base

RUN apt-get update && apt-get install -y --no-install-recommends \
    nmap whatweb curl wget git build-essential perl gobuster \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN mkdir -p /data/uploads /data/reports /data/scan_output

EXPOSE 8000
CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
