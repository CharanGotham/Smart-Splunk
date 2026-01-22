FROM python:3.11-slim

WORKDIR /app

# Copy application files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# Run as non-root user
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

# Environment defaults
ENV LOG_INTERVAL=5
ENV APP_NAME=splunk-log-test
ENV PYTHONUNBUFFERED=1

CMD ["python", "app.py"]
