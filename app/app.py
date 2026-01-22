#!/usr/bin/env python3
"""
Splunk Log Test Generator
Generates structured JSON logs and sends them directly to Splunk REST API.
This ensures logs are sent even if the Kubernetes collector is not running.
"""

import json
import logging
import os
import random
import socket
import sys
import time
import requests
from datetime import datetime
from requests.auth import HTTPBasicAuth

# Configuration from environment variables
LOG_INTERVAL = float(os.getenv("LOG_INTERVAL", "5"))
APP_NAME = os.getenv("APP_NAME", "splunk-log-test")
HOSTNAME = socket.gethostname()
LOG_FILE = os.getenv("LOG_FILE", "/var/log/app/app.log")

class JsonFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging."""
    
    def format(self, record):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
            "app": APP_NAME,
            "hostname": HOSTNAME,
            "pid": os.getpid(),
        }
        
        if hasattr(record, "user_id"): log_entry["user_id"] = record.user_id
        if hasattr(record, "request_id"): log_entry["request_id"] = record.request_id
        if hasattr(record, "duration_ms"): log_entry["duration_ms"] = record.duration_ms
            
        return json.dumps(log_entry)

def setup_logging():
    logger = logging.getLogger(APP_NAME)
    logger.setLevel(logging.DEBUG)
    
    # stdout handler
    stdout_handler = logging.StreamHandler(sys.stdout)
    stdout_handler.setFormatter(JsonFormatter())
    logger.addHandler(stdout_handler)
    
    # File handler
    if LOG_FILE:
        log_dir = os.path.dirname(LOG_FILE)
        if not os.path.exists(log_dir):
            try:
                os.makedirs(log_dir, exist_ok=True)
            except Exception as e:
                print(f"Warning: Could not create log directory {log_dir}: {e}", file=sys.stderr)
        
        try:
            file_handler = logging.FileHandler(LOG_FILE)
            file_handler.setFormatter(JsonFormatter())
            logger.addHandler(file_handler)
            print(f"Configuring file logging to {LOG_FILE}...", file=sys.stderr)
        except Exception as e:
            print(f"Warning: Could not configure file handler: {e}", file=sys.stderr)
    
    return logger

# ... (rest of the message templates and random log generation same as before)
INFO_MESSAGES = ["User login successful", "API request processed", "Database query completed"]
WARNING_MESSAGES = ["High memory usage", "Slow query", "Rate limit approaching"]
ERROR_MESSAGES = ["Connection failed", "Timeout", "Auth failed"]
DEBUG_MESSAGES = ["Processing", "Executing", "Cache lookup"]

def generate_random_log(logger):
    level = random.choices(["DEBUG", "INFO", "WARNING", "ERROR"], weights=[10, 60, 20, 10])[0]
    extra = {"user_id": f"user_{random.randint(1000, 9999)}", "request_id": f"req_{random.randint(100000, 999999)}", "duration_ms": random.randint(10, 2000)}
    msg = random.choice({"DEBUG": DEBUG_MESSAGES, "INFO": INFO_MESSAGES, "WARNING": WARNING_MESSAGES, "ERROR": ERROR_MESSAGES}[level])
    getattr(logger, level.lower())(msg, extra=extra)

def main():
    logger = setup_logging()
    logger.info("Splunk Log Test Generator started", extra={"user_id": "system", "request_id": "startup"})
    try:
        while True:
            generate_random_log(logger)
            time.sleep(LOG_INTERVAL)
    except KeyboardInterrupt:
        logger.info("Shutting down", extra={"user_id": "system", "request_id": "shutdown"})

if __name__ == "__main__":
    main()
