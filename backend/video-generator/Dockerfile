FROM python:3.11-slim

WORKDIR /app

# Install build-essential for C extensions (grpcio, etc.)
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir --upgrade google-genai

COPY . .

EXPOSE 8004

CMD ["sh", "-c", "uvicorn main_ai_video:app --host 0.0.0.0 --port ${PORT:-8004}"]
