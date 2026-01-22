# IKP-Style Logging Replication Guide

This guide describes how to replicate the IKP (Internal Kubernetes Platform) logging flow using a sidecar pattern and a mock Splunk receiver. This setup is ideal for local development and testing of logging configurations without needing a real Splunk instance.

## Architecture
The logging flow consists of three main components:
1.  **Log Generator**: A Python application that produces structured JSON logs.
2.  **Fluentd Sidecar**: A sidecar container that tails the logs and forwards them.
3.  **Mock Splunk Receiver**: A Flask service that mimics a Splunk HEC (HTTP Event Collector) endpoint.

```mermaid
graph LR
    subgraph "Log Generator Pod"
        App[Python App] -- writes to --> Vol[(Shared Volume)]
        Sidecar[Fluentd Sidecar] -- tails --> Vol
    end
    Sidecar -- HTTP POST --> Mock[Mock Splunk Service]
    Mock -- writes to --> MockFile[(Captured Logs File)]
```

---

## 1. Directory Structure
```text
.
├── app/
│   ├── app.py              # Log generator logic
│   ├── Dockerfile          # App container definition
│   └── requirements.txt    # Python dependencies
├── mock-splunk/
│   ├── mock_splunk.py      # Flask mock receiver
│   └── Dockerfile          # Mock receiver definition
└── k8s/
    ├── namespace.yaml      # Target namespace
    ├── configmap.yaml      # App configuration
    ├── deployment.yaml     # App + Sidecar deployment
    ├── mock-splunk.yaml    # Mock receiver deployment & service
    └── sidecar-config.yaml # Fluentd configuration
```

---

## 2. Component Configuration

### A. Application (`app/app.py`)
The app MUST write logs to a shared file path (e.g., `/var/log/app/app.log`) in addition to `stdout`.

### B. Fluentd Sidecar (`k8s/sidecar-config.yaml`)
Configure Fluentd to tail the `/var/log/app/app.log` file and use the `http` output plugin to forward to the mock service.

### C. Kubernetes Deployment (`k8s/deployment.yaml`)
- Use an `emptyDir` volume shared between the containers.
- Include standard IKP annotations (e.g., `hsbc/splunk_index_id`).

---

## 3. Deployment Steps

### Step 1: Initialize Environment
Ensure Minikube is running and your shell is pointed to its Docker daemon:
```bash
minikube start
eval $(minikube docker-env)
```

### Step 2: Build Images
```bash
# Build Log Generator
docker build -t splunk-log-test:latest app/

# Build Mock Splunk
docker build -t mock-splunk:latest mock-splunk/
```

### Step 3: Apply Manifests
```bash
kubectl apply -f k8s/
```

---

## 4. Verification

### Check Pod Status
```bash
kubectl get pods -n splunk-test
```
You should see:
- `log-generator` with **2/2** containers ready.
- `mock-splunk` with **1/1** container ready.

### Verify Logs in Mock Splunk
Run the following to see if logs are hitting the mock receiver:
```bash
kubectl exec -n splunk-test deployment/mock-splunk -- cat /data/mock_splunk_logs.txt
```

---

## 5. Troubleshooting
- **No logs in Mock Splunk**: Check sidecar logs: 
  `kubectl logs -n splunk-test -l app=log-generator -c splunk-sidecar`
- **Permission Errors**: Ensure the shared volume `/var/log/app` is writable by the application user.
- **Service Discovery**: Ensure the sidecar uses the correct FQDN: `mock-splunk.splunk-test.svc.cluster.local`.
