FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r /requirements.txt 2>/dev/null || \
    pip install --no-cache-dir -r /app/requirements.txt

COPY . /app/

EXPOSE 8000
