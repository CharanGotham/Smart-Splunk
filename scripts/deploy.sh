#!/bin/bash
# Deploy Splunk Log Test to Minikube
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== Splunk Log Test Deployment ==="

# Check if minikube is running
if ! minikube status | grep -q "Running"; then
    echo "Starting Minikube..."
    minikube start --driver=docker
fi

# Configure Docker to use Minikube's daemon
echo "Configuring Docker for Minikube..."
eval $(minikube docker-env)

# Build Docker image
echo "Building Docker image..."
cd "$PROJECT_DIR/app"
docker build -t splunk-log-test:latest .

# Apply Kubernetes manifests
echo "Deploying to Kubernetes..."
cd "$PROJECT_DIR/k8s"
kubectl apply -f namespace.yaml
kubectl apply -f configmap.yaml
kubectl apply -f deployment.yaml

# Wait for deployment
echo "Waiting for deployment to be ready..."
kubectl -n splunk-test wait --for=condition=available deployment/log-generator --timeout=60s

# Install Splunk Connect for Kubernetes (optional)
read -p "Install Splunk Connect for Kubernetes? (y/n): " INSTALL_SCK
if [ "$INSTALL_SCK" = "y" ]; then
    echo "Adding Splunk Helm repo..."
    helm repo add splunk https://splunk.github.io/splunk-connect-for-kubernetes/
    helm repo update
    
    echo "Installing Splunk Connect for Kubernetes..."
    helm install splunk-connect splunk/splunk-connect-for-kubernetes \
        -f "$PROJECT_DIR/helm/splunk-connect-values.yaml" \
        --namespace splunk-test
fi

echo ""
echo "=== Deployment Complete ==="
echo ""
echo "Check pod status:"
echo "  kubectl get pods -n splunk-test"
echo ""
echo "View logs:"
echo "  kubectl logs -f -n splunk-test deployment/log-generator"
echo ""
echo "Check Splunk for data:"
echo "  index=splunk_test | head 20"
