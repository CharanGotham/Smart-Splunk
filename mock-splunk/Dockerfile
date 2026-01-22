FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir flask
COPY mock_splunk.py .
RUN mkdir -p /data && chmod 777 /data
EXPOSE 8080
ENV PYTHONUNBUFFERED=1
CMD ["python", "mock_splunk.py"]
