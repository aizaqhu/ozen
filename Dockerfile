FROM python:3.11-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY transcribe.py .

# Cache directory for whisper models so they survive container restarts when mounted.
ENV XDG_CACHE_HOME=/cache
VOLUME ["/cache"]

ENTRYPOINT ["python", "transcribe.py"]
