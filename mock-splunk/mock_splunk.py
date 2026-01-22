from flask import Flask, request
import os
import json
from datetime import datetime

app = Flask(__name__)
LOG_FILE = "/data/mock_splunk_logs.txt"

# Ensure log directory exists
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

@app.route('/services/receivers/simple', methods=['POST'])
def receive_logs():
    data = request.get_data(as_text=True)
    
    # Simple write to text file as requested
    with open(LOG_FILE, "a") as f:
        f.write(data + "\n")
    
    # Print to stdout for visibility
    print(f"Captured: {data}")
    
    return "OK", 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8089)
