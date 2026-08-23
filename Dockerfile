FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Ensure all Python packages have __init__.py files
RUN touch backend/__init__.py \
    backend/conversation/__init__.py \
    backend/interruption/__init__.py \
    backend/llm/__init__.py \
    backend/stt/__init__.py \
    backend/tts/__init__.py \
    backend/utils/__init__.py

ENV PYTHONPATH=/app

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
